"""Signup, login, logout.

Nothing here stores a password or hashes anything. It just passes credentials
to Supabase and hands back the tokens Supabase signs.
"""

from fastapi import APIRouter, Depends, HTTPException, Response

from app.core.security import get_current_user
from app.core.supabase_client import supabase
from app.schemas.auth import Credentials, ErrorResponse, SignupResponse, TokenResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


def user_dict(user):
    """Only the safe fields. No tokens, no internal stuff."""
    if user is None:
        return {}
    return {
        "id": str(user.id),
        "email": user.email,
        "created_at": str(user.created_at) if user.created_at else None,
    }


@router.post(
    "/signup",
    status_code=201,
    response_model=SignupResponse,
    summary="Create a new user account",
    responses={400: {"model": ErrorResponse}},
)
def signup(payload: Credentials):
    # If email or password was missing, Pydantic already returned 400 and we
    # never got here.
    try:
        result = supabase.auth.sign_up(
            {"email": payload.email, "password": payload.password}
        )
    except Exception as e:
        # Usually a duplicate email or a password Supabase considers too weak.
        raise HTTPException(400, getattr(e, "message", None) or "Could not create user")

    if result.user is None:
        raise HTTPException(400, "Could not create user")

    return SignupResponse(message="User registered successfully", user=user_dict(result.user))


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in and get a JWT",
    responses={400: {"model": ErrorResponse}, 401: {"model": ErrorResponse}},
)
def login(payload: Credentials):
    try:
        result = supabase.auth.sign_in_with_password(
            {"email": payload.email, "password": payload.password}
        )
    except Exception:
        # Same message for "no such user" and "wrong password" on purpose,
        # otherwise this endpoint tells people which emails are registered.
        raise HTTPException(401, "Invalid login credentials")

    session = result.session
    if session is None or not session.access_token:
        raise HTTPException(401, "Invalid login credentials")

    return TokenResponse(
        access_token=session.access_token,
        refresh_token=session.refresh_token,
        expires_in=session.expires_in,
        user=user_dict(result.user),
    )


@router.post(
    "/logout",
    status_code=204,
    summary="Log out (needs a token)",
    responses={204: {"description": "Logged out"}, 401: {"model": ErrorResponse}},
)
def logout(current_user: dict = Depends(get_current_user)):
    # Protected route, so it uses the same guard as everything else. If you
    # don't send a token you get 401 before any of this runs.
    try:
        # The sign-out call that takes the user's own JWT. The plain
        # supabase.auth.sign_out() reads a session stored on the client, which
        # doesn't work on a shared server-side client handling many users.
        supabase.auth.admin.sign_out(current_user["access_token"], "global")
    except Exception:
        # Session already gone? Still a successful logout as far as the client
        # is concerned.
        pass

    return Response(status_code=204)
