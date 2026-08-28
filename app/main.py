"""FlyRank W2 A4 - Auth: Login & protect. Python lane (FastAPI + Supabase).

Run with:  uvicorn app.main:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.supabase_client import supabase
from app.routers import auth, protected, public

app = FastAPI(
    title="FlyRank Auth API",
    version="1.0.0",
    description=(
        "Secure API using Supabase Auth.\n\n"
        "To try a protected route:\n"
        "1. POST /auth/signup to make an account\n"
        "2. POST /auth/login and copy the `access_token`\n"
        "3. Click the **Authorize** padlock at the top right, paste the token, "
        "then use **Try it out** on anything under *Protected*"
    ),
)

app.include_router(auth.router)
app.include_router(public.router)
app.include_router(protected.router)


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    # Makes every error come back as {"error": "..."} instead of FastAPI's
    # default {"detail": "..."}.
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # FastAPI returns 422 for a bad body but the assignment wants 400, so this
    # rewrites it. Missing email or password gets rejected here, before any
    # Supabase call happens.
    errors = exc.errors()
    if not errors:
        return JSONResponse(status_code=400, content={"error": "Invalid request body"})

    first = errors[0]
    field = ".".join(str(p) for p in first.get("loc", []) if p != "body")
    message = first.get("msg", "Invalid request body")
    return JSONResponse(
        status_code=400,
        content={"error": f"{field}: {message}" if field else message},
    )


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    # Don't ever send a stack trace to the client.
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


@app.on_event("startup")
def startup():
    supabase.auth.get_session()  # cheap call, proves the client is set up
    print(f"Server running and connected to Supabase on http://localhost:{settings.PORT}")
    print(f"Docs: http://localhost:{settings.PORT}/docs")
