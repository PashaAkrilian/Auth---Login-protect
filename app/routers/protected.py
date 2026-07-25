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


@router.get("/profile")
async def profile(user: User = Depends(get_current_user)):
    return serialize_user(user)


@router.get("/dashboard")
async def dashboard(user: User = Depends(get_current_user)):
    return {
        "message": f"Welcome back, {user.email}!",
        "user": serialize_user(user),
    }
