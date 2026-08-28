"""The auth guard. Every protected route depends on this one function."""

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.supabase_client import supabase

# auto_error=False so FastAPI doesn't raise its own error first. We want our
# own {"error": "..."} shape, not the default {"detail": "..."}.
bearer_scheme = HTTPBearer(
    scheme_name="BearerAuth",
    description="Paste the access_token you got from POST /auth/login.",
    auto_error=False,
)


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    # Step 1 (stage 2): is there even a token?
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Access token required", {"WWW-Authenticate": "Bearer"})

    token = credentials.credentials.strip()
    if not token:
        raise HTTPException(401, "Access token required", {"WWW-Authenticate": "Bearer"})

    # Step 2 (stage 3): is the token real? Only Supabase can answer that, so
    # this is an actual network call and not just decoding the JWT locally.
    try:
        result = supabase.auth.get_user(token)
    except Exception:
        # Expired, tampered with, already revoked... all the same to the client.
        # Don't pass the real error back, it can leak details.
        raise HTTPException(401, "Invalid or expired token", {"WWW-Authenticate": "Bearer"})

    if result is None or result.user is None:
        raise HTTPException(401, "Invalid or expired token", {"WWW-Authenticate": "Bearer"})

    user = result.user
    current_user = {
        "id": str(user.id),
        "email": user.email,
        "created_at": str(user.created_at) if user.created_at else None,
        "access_token": token,
    }

    # Same idea as req.user in Express.
    request.state.user = current_user
    return current_user
