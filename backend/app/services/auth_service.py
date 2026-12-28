"""User registration, HS256 JWT authentication, server-side jti revocation, and account management."""

from dataclasses import dataclass
from datetime import datetime, timezone
import uuid
from fastapi import Depends, HTTPException, Request, Response, status

from app.core.config import (
    COOKIE_SAMESITE,
    COOKIE_SECURE,
    SESSION_COOKIE_NAME,
    SESSION_TTL_HOURS,
)
from app.core.security import (
    create_access_jwt,
    decode_and_verify_jwt,
    hash_password,
    hash_session_token,
    verify_password,
)
from app.db.database import get_db_connection, utc_now_iso
from app.schemas.auth import UserProfileResponse
from app.services.storage_service import delete_user_private_storage

_DUMMY_HASH = hash_password("DummyTimingGuard123")


@dataclass(slots=True)
class AuthenticatedUser:
    id: str
    full_name: str
    email: str
    created_at: str
    updated_at: str
    session_id: str
    session_expires_at: str

    def to_profile(self) -> UserProfileResponse:
        return UserProfileResponse(
            id=self.id,
            full_name=self.full_name,
            email=self.email,
            created_at=self.created_at,
            updated_at=self.updated_at,
            session_expires_at=self.session_expires_at,
        )


def _log_activity(conn, user_id: str, action: str, summary: str, report_id: str | None = None) -> None:
    conn.execute(
        """
        INSERT INTO activity_logs (user_id, report_id, action, summary, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, report_id, action, summary, utc_now_iso()),
    )


def set_session_cookie(response: Response, jwt_token: str) -> None:
    max_age = SESSION_TTL_HOURS * 3600
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=jwt_token,
        max_age=max_age,
        expires=max_age,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
    )


def _create_jwt_session(conn, user_id: str) -> tuple[str, str, str]:
    session_id = str(uuid.uuid4())
    jwt_token, _jti, jti_hash, now_dt, exp_dt = create_access_jwt(user_id=user_id)
    conn.execute(
        """
        INSERT INTO sessions (id, user_id, token_hash, created_at, expires_at, revoked_at)
        VALUES (?, ?, ?, ?, ?, NULL)
        """,
        (session_id, user_id, jti_hash, now_dt.isoformat(), exp_dt.isoformat()),
    )
    return session_id, jwt_token, exp_dt.isoformat()


def register_user(full_name: str, email: str, password: str) -> tuple[UserProfileResponse, str]:
    now = utc_now_iso()
    user_id = str(uuid.uuid4())
    pw_hash = hash_password(password)

    with get_db_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email address already exists.",
            )

        conn.execute(
            """
            INSERT INTO users (id, full_name, email, password_hash, created_at, updated_at, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
            """,
            (user_id, full_name, email, pw_hash, now, now),
        )
        _, jwt_token, expires_at = _create_jwt_session(conn, user_id)
        _log_activity(conn, user_id, "account_registered", "Registered account")

    return (
        UserProfileResponse(
            id=user_id,
            full_name=full_name,
            email=email,
            created_at=now,
            updated_at=now,
            session_expires_at=expires_at,
        ),
        jwt_token,
    )


def login_user(email: str, password: str) -> tuple[UserProfileResponse, str]:
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT id, full_name, email, password_hash, created_at, updated_at, is_active
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

        if row is None or not row["is_active"]:
            verify_password(password, _DUMMY_HASH)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        if not verify_password(password, row["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        _, jwt_token, expires_at = _create_jwt_session(conn, row["id"])
        _log_activity(conn, row["id"], "login", "Signed in")

    return (
        UserProfileResponse(
            id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            session_expires_at=expires_at,
        ),
        jwt_token,
    )


def _extract_jwt_from_request(request: Request) -> str | None:
    cookie_val = request.cookies.get(SESSION_COOKIE_NAME)
    if cookie_val:
        return cookie_val
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:].strip() or None
    return None


def get_current_user(request: Request) -> AuthenticatedUser:
    jwt_token = _extract_jwt_from_request(request)
    claims = decode_and_verify_jwt(jwt_token)
    if not claims:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required or session expired. Please sign in to continue.",
        )

    jti_hash = hash_session_token(claims["jti"])
    sub_user_id = claims["sub"]
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT
                s.id AS session_id,
                s.expires_at AS expires_at,
                s.revoked_at AS revoked_at,
                u.id AS user_id,
                u.full_name AS full_name,
                u.email AS email,
                u.created_at AS created_at,
                u.updated_at AS updated_at,
                u.is_active AS is_active
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ? AND u.id = ?
            """,
            (jti_hash, sub_user_id),
        ).fetchone()

        if row is None or row["revoked_at"] is not None or not row["is_active"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session is invalid or signed out. Please sign in again.",
            )

        expires_dt = datetime.fromisoformat(row["expires_at"])
        if expires_dt <= datetime.now(timezone.utc):
            conn.execute(
                "UPDATE sessions SET revoked_at = ? WHERE id = ?",
                (utc_now_iso(), row["session_id"]),
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your session has expired. Please sign in again.",
            )

    return AuthenticatedUser(
        id=row["user_id"],
        full_name=row["full_name"],
        email=row["email"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        session_id=row["session_id"],
        session_expires_at=row["expires_at"],
    )


def revoke_current_session(request: Request) -> None:
    jwt_token = _extract_jwt_from_request(request)
    claims = decode_and_verify_jwt(jwt_token)
    if not claims:
        return
    jti_hash = hash_session_token(claims["jti"])
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT id, user_id FROM sessions WHERE token_hash = ? AND revoked_at IS NULL",
            (jti_hash,),
        ).fetchone()
        if row is not None:
            conn.execute(
                "UPDATE sessions SET revoked_at = ? WHERE id = ?",
                (utc_now_iso(), row["id"]),
            )
            _log_activity(conn, row["user_id"], "logout", "Signed out")


def update_user_profile(
    current_user: AuthenticatedUser,
    full_name: str,
    email: str,
) -> UserProfileResponse:
    now = utc_now_iso()
    with get_db_connection() as conn:
        if email != current_user.email:
            clash = conn.execute(
                "SELECT id FROM users WHERE email = ? AND id != ?",
                (email, current_user.id),
            ).fetchone()
            if clash is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="That email address is already registered to another account.",
                )
        conn.execute(
            """
            UPDATE users
            SET full_name = ?, email = ?, updated_at = ?
            WHERE id = ?
            """,
            (full_name, email, now, current_user.id),
        )
        _log_activity(conn, current_user.id, "profile_updated", "Updated profile settings")

    return UserProfileResponse(
        id=current_user.id,
        full_name=full_name,
        email=email,
        created_at=current_user.created_at,
        updated_at=now,
        session_expires_at=current_user.session_expires_at,
    )


def change_user_password(
    current_user: AuthenticatedUser,
    current_password: str,
    new_password: str,
) -> str:
    now = utc_now_iso()
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE id = ?",
            (current_user.id,),
        ).fetchone()
        if row is None or not verify_password(current_password, row["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )
        new_hash = hash_password(new_password)
        conn.execute(
            "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
            (new_hash, now, current_user.id),
        )
        conn.execute(
            "UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
            (now, current_user.id),
        )
        _, new_jwt_token, _ = _create_jwt_session(conn, current_user.id)
        _log_activity(conn, current_user.id, "password_changed", "Updated account password")
    return new_jwt_token


def delete_user_account(current_user: AuthenticatedUser, password: str) -> None:
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE id = ?",
            (current_user.id,),
        ).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password verification failed. Account was not deleted.",
            )
        conn.execute("DELETE FROM users WHERE id = ?", (current_user.id,))

    delete_user_private_storage(current_user.id)


def require_authenticated_user(
    user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    return user
