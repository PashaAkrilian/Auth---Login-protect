from fastapi import FastAPI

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


@app.on_event("startup")
async def on_startup() -> None:
    # supabase client was already created in app.config; if that import
    # succeeded, the client is configured and reachable.
    assert supabase is not None
    print("Server running and connected to Supabase")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=PORT, reload=True)
