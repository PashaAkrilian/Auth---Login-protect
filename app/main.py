from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.config import PORT, supabase
from app.routers import auth, protected, public

app = FastAPI(
    title="Auth - Login & Protect",
    description="A small API demonstrating Supabase-backed authentication and route protection.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(public.router)
app.include_router(protected.router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    # Normalizes FastAPI's default {"detail": ...} body to {"error": ...} so
    # every error response in this API (signup/login/protected routes alike)
    # shares one shape.
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.on_event("startup")
async def on_startup() -> None:
    # supabase client was already created in app.config; if that import
    # succeeded, the client is configured and reachable.
    assert supabase is not None
    print("Server running and connected to Supabase")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=PORT, reload=True)
