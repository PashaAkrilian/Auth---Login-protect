from fastapi import APIRouter, Depends
from supabase_auth.types import User

from app.dependencies import get_current_user

router = APIRouter(prefix="/protected", tags=["protected"])


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@router.get(
    "/profile",
    summary="Read private user profile data",
    responses={
        200: {"description": "The authenticated user's id, email, and created_at"},
        401: {"description": "Missing, invalid, or expired token"},
    },
)
async def profile(user: User = Depends(get_current_user)):
    return serialize_user(user)


@router.get(
    "/dashboard",
    summary="Second protected route (demonstrates the shared auth dependency)",
    responses={
        200: {"description": "A personalized welcome message"},
        401: {"description": "Missing, invalid, or expired token"},
    },
)
async def dashboard(user: User = Depends(get_current_user)):
    return {
        "message": f"Welcome back, {user.email}!",
        "user": serialize_user(user),
    }
