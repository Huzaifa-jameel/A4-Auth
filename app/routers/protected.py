"""Routes behind the guard.

None of these check the token themselves, that's the whole point of putting the
check in a dependency. Adding another protected route is one line.
"""

from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.schemas.auth import ErrorResponse, UserProfile

router = APIRouter(
    prefix="/protected",
    tags=["Protected"],
    # Applies to every route below, and it's what puts the padlock on them in
    # Swagger.
    dependencies=[Depends(get_current_user)],
    responses={401: {"model": ErrorResponse}},
)


@router.get("/profile", response_model=UserProfile, summary="The logged in user's profile")
def profile(current_user: dict = Depends(get_current_user)):
    return UserProfile(
        id=current_user["id"],
        email=current_user["email"],
        created_at=current_user["created_at"],
    )


@router.get("/dashboard", summary="Second protected route, same guard")
def dashboard(current_user: dict = Depends(get_current_user)):
    # Stage 4 checkpoint: this route has no auth code of its own and is still
    # protected.
    return {
        "message": f"Welcome back, {current_user['email']}.",
        "user_id": current_user["id"],
    }
