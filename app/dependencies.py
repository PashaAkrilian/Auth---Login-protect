from typing import Optional

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase_auth.errors import AuthApiError
from supabase_auth.types import User

from app.config import supabase

# auto_error=False: missing/malformed headers resolve to `None` credentials
# here instead of FastAPI's default 403, so we can raise our own 401 with the
# {"error": ...} body shape the assignment requires.
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> User:
    """Reusable auth guard: verifies the bearer token against Supabase.

    Any route that depends on this only runs its own logic once a valid,
    non-expired token has been confirmed with Supabase.
    """
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Access token required")

    try:
        result = supabase.auth.get_user(credentials.credentials)
    except AuthApiError:
        result = None

    if not result or not result.user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return result.user
