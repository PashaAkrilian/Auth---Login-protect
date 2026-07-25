from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials
from supabase_auth.errors import AuthApiError
from supabase_auth.types import User

from app.config import supabase
from app.dependencies import bearer_scheme, get_current_user
from app.schemas import AuthCredentials

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    status_code=201,
    summary="Create a new user account",
    responses={
        201: {"description": "User created"},
        400: {"description": "Missing email/password, or Supabase rejected the signup"},
    },
)
async def signup(credentials: AuthCredentials):
    if not credentials.email or not credentials.password:
        return JSONResponse(
            status_code=400,
            content={"error": "email and password are required"},
        )

    try:
        result = supabase.auth.sign_up(
            {"email": credentials.email, "password": credentials.password}
        )
    except AuthApiError as exc:
        return JSONResponse(status_code=400, content={"error": exc.message})

    return JSONResponse(
        status_code=201,
        content=result.user.model_dump(mode="json") if result.user else None,
    )


@router.post(
    "/login",
    summary="Authenticate user & return JWT",
    responses={
        200: {"description": "Access token, refresh token, and user issued"},
        400: {"description": "Missing email/password"},
        401: {"description": "Invalid login credentials"},
    },
)
async def login(credentials: AuthCredentials):
    if not credentials.email or not credentials.password:
        return JSONResponse(
            status_code=400,
            content={"error": "email and password are required"},
        )

    try:
        result = supabase.auth.sign_in_with_password(
            {"email": credentials.email, "password": credentials.password}
        )
    except AuthApiError:
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid login credentials"},
        )

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
        "token_type": result.session.token_type,
        "expires_in": result.session.expires_in,
        "user": result.user.model_dump(mode="json") if result.user else None,
    }


@router.post(
    "/logout",
    status_code=204,
    summary="Terminate the user session",
    responses={
        204: {"description": "Session terminated"},
        401: {"description": "Missing, invalid, or expired token"},
    },
)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    user: User = Depends(get_current_user),
):
    # get_user (inside get_current_user) already confirmed this token is
    # valid, so admin.sign_out only needs the anon key + the user's own
    # token - no service_role key required, unlike most other admin.* calls.
    supabase.auth.admin.sign_out(credentials.credentials, "global")
    return Response(status_code=204)
