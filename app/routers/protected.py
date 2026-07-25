from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from supabase_auth.errors import AuthApiError

from app.config import supabase

router = APIRouter(prefix="/protected", tags=["protected"])


def extract_bearer_token(authorization_header: str | None) -> str | None:
    """Pull the raw token out of an 'Authorization: Bearer <token>' header."""
    if not authorization_header:
        return None
    parts = authorization_header.split(" ")
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
        return None
    return parts[1]


@router.get("/profile")
async def profile(request: Request):
    token = extract_bearer_token(request.headers.get("authorization"))
    if not token:
        return JSONResponse(
            status_code=401, content={"error": "Access token required"}
        )

    try:
        result = supabase.auth.get_user(token)
    except AuthApiError:
        result = None

    if not result or not result.user:
        return JSONResponse(
            status_code=401, content={"error": "Invalid or expired token"}
        )

    user = result.user
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
