"""Open route. No token needed."""

from fastapi import APIRouter

from app.schemas.auth import PublicInfo

router = APIRouter(prefix="/public", tags=["Public"])


@router.get("/info", response_model=PublicInfo, summary="Public data, no auth")
def public_info():
    return PublicInfo(message="Welcome stranger! This info is public.")
