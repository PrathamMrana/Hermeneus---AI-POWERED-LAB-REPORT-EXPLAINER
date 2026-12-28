"""Cryptographic password hashing and HS256 JWT generation/verification helpers."""

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
import secrets

from app.core.config import AUTH_SECRET_KEY, SESSION_TTL_HOURS

_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_DKLEN = 32


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode((segment + padding).encode("ascii"))


def hash_password(password: str) -> str:
    """Hash a plaintext password using memory-hard scrypt with per-user 16-byte random salt."""
    salt = os.urandom(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_DKLEN,
    )
    return (
        f"scrypt${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}$"
        f"{base64.urlsafe_b64encode(salt).decode('ascii')}$"
        f"{base64.urlsafe_b64encode(derived).decode('ascii')}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against stored scrypt parameters in constant time."""
    try:
        algo, n_s, r_s, p_s, salt_b64, hash_b64 = stored_hash.split("$", 5)
        if algo != "scrypt":
            return False
        salt = base64.urlsafe_b64decode(salt_b64.encode("ascii"))
        expected = base64.urlsafe_b64decode(hash_b64.encode("ascii"))
        candidate = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=int(n_s),
            r=int(r_s),
            p=int(p_s),
            dklen=len(expected),
        )
        return hmac.compare_digest(candidate, expected)
    except (ValueError, TypeError):
        return False


def create_access_jwt(
    user_id: str,
    jti: str | None = None,
    ttl_hours: int | None = None,
) -> tuple[str, str, str, datetime, datetime]:
    """
    Create a signed RFC 7519 HS256 JWT backed by a unique server-tracked `jti`.

    Returns `(jwt_token, jti, token_hash, issued_at_dt, expires_at_dt)`.
    """
    now = datetime.now(timezone.utc)
    hours = SESSION_TTL_HOURS if ttl_hours is None else ttl_hours
    expires = now + timedelta(hours=hours)
    token_jti = jti or secrets.token_urlsafe(24)

    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": user_id,
        "jti": token_jti,
        "iss": "hermeneus",
        "iat": int(now.timestamp()),
        "exp": int(expires.timestamp()),
    }

    header_b64 = _b64url_encode(
        json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    payload_b64 = _b64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig_bytes = hmac.new(
        AUTH_SECRET_KEY.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    jwt_token = f"{header_b64}.{payload_b64}.{_b64url_encode(sig_bytes)}"
    return jwt_token, token_jti, hash_session_token(token_jti), now, expires


def decode_and_verify_jwt(token: str | None) -> dict | None:
    """Verify HS256 signature and standard claims (`alg`, `sub`, `jti`, `exp`) cleanly."""
    if not token or token.count(".") != 2:
        return None
    try:
        header_b64, payload_b64, sig_b64 = token.split(".")
        header = json.loads(_b64url_decode(header_b64).decode("utf-8"))
        if header.get("alg") != "HS256" or header.get("typ") != "JWT":
            return None

        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_sig = hmac.new(
            AUTH_SECRET_KEY.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        provided_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(provided_sig, expected_sig):
            return None

        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        if not payload.get("sub") or not payload.get("jti"):
            return None
        exp = payload.get("exp")
        if not isinstance(exp, (int, float)):
            return None
        if datetime.fromtimestamp(exp, tz=timezone.utc) <= datetime.now(timezone.utc):
            return None
        return payload
    except (ValueError, TypeError, json.JSONDecodeError, UnicodeDecodeError):
        return None


def hash_session_token(raw_jti: str) -> str:
    """Return SHA-256 hex digest of a JWT's `jti` for safe server-side revocation indexing."""
    return hashlib.sha256(raw_jti.encode("utf-8")).hexdigest()
