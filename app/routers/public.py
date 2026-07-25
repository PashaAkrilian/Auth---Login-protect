from fastapi import APIRouter

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/info", summary="Read public, unprotected data")
async def info():
    return {"message": "Welcome stranger! This info is public."}
