from fastapi import APIRouter
from fastapi.responses import JSONResponse
from supabase_auth.errors import AuthApiError

from app.config import supabase
from app.schemas import AuthCredentials

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=201)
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


@router.post("/login")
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
