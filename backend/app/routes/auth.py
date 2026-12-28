"""Authentication, session management, profile settings, and account deletion routes."""

from fastapi import APIRouter, Depends, Request, Response, status

from app.core.config import AUTH_RATE_LIMIT_PER_MIN
from app.core.rate_limit import enforce_rate_limit, get_client_key
from app.schemas.auth import (
    AuthStatusResponse,
    ChangePasswordRequest,
    DeleteAccountRequest,
    LoginRequest,
    RegisterRequest,
    UpdateProfileRequest,
    UserProfileResponse,
)
from app.services.auth_service import (
    AuthenticatedUser,
    change_user_password,
    clear_session_cookie,
    delete_user_account,
    login_user,
    register_user,
    require_authenticated_user,
    revoke_current_session,
    set_session_cookie,
    update_user_profile,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserProfileResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
) -> UserProfileResponse:
    enforce_rate_limit(
        "auth_register",
        get_client_key(request),
        max_requests=AUTH_RATE_LIMIT_PER_MIN,
    )
    user, cookie_value = register_user(
        full_name=payload.full_name,
        email=payload.email,
        password=payload.password,
    )
    set_session_cookie(response, cookie_value)
    return user


@router.post(
    "/login",
    response_model=UserProfileResponse,
    summary="Authenticate user and start persistent HttpOnly session",
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
) -> UserProfileResponse:
    enforce_rate_limit(
        "auth_login",
        get_client_key(request, suffix=payload.email),
        max_requests=AUTH_RATE_LIMIT_PER_MIN,
    )
    user, cookie_value = login_user(email=payload.email, password=payload.password)
    set_session_cookie(response, cookie_value)
    return user


@router.post(
    "/logout",
    response_model=AuthStatusResponse,
    summary="Sign out and revoke active server-side session",
)
def logout(request: Request, response: Response) -> AuthStatusResponse:
    revoke_current_session(request)
    clear_session_cookie(response)
    return AuthStatusResponse(authenticated=False, message="Signed out successfully.")


@router.get(
    "/me",
    response_model=UserProfileResponse,
    summary="Return currently authenticated user profile",
)
def get_me(
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> UserProfileResponse:
    return current_user.to_profile()


@router.patch(
    "/profile",
    response_model=UserProfileResponse,
    summary="Update user profile details",
)
def update_profile(
    payload: UpdateProfileRequest,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> UserProfileResponse:
    return update_user_profile(
        current_user=current_user,
        full_name=payload.full_name,
        email=payload.email,
    )


@router.post(
    "/change-password",
    response_model=AuthStatusResponse,
    summary="Change account password and revoke prior sessions",
)
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    response: Response,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> AuthStatusResponse:
    enforce_rate_limit(
        "auth_change_pw",
        get_client_key(request, suffix=current_user.id),
        max_requests=AUTH_RATE_LIMIT_PER_MIN,
    )
    new_cookie = change_user_password(
        current_user=current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )
    set_session_cookie(response, new_cookie)
    return AuthStatusResponse(
        authenticated=True,
        message="Password updated successfully. All other active sessions have been signed out.",
        user=current_user.to_profile(),
    )


@router.delete(
    "/account",
    response_model=AuthStatusResponse,
    summary="Permanently delete account, stored DOCX files, and report history",
)
def delete_account(
    payload: DeleteAccountRequest,
    response: Response,
    current_user: AuthenticatedUser = Depends(require_authenticated_user),
) -> AuthStatusResponse:
    delete_user_account(current_user=current_user, password=payload.password)
    clear_session_cookie(response)
    return AuthStatusResponse(
        authenticated=False,
        message="Account and all associated reports deleted permanently.",
    )
