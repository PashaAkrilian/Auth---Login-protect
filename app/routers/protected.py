from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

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

    # Token format is present, but not verified against Supabase yet - that
    # comes in Stage 3.
    return {"note": "token received, verification not implemented yet"}
