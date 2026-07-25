from typing import Optional

from pydantic import BaseModel


class AuthCredentials(BaseModel):
    """Shared shape for signup/login bodies.

    Fields are optional here on purpose: we want our route handlers to return
    a 400 with a clear JSON error for missing fields, instead of FastAPI's
    default 422 validation error.
    """

    email: Optional[str] = None
    password: Optional[str] = None
