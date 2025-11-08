from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_db
from src.api.deps import get_profile_from_user
from src.models.user import Profile
from src.schemas.home import HomeFeedResponse
from src.services.home_service import HomeService

router = APIRouter()

@router.get("/profiles/{profile_id}/home", response_model=HomeFeedResponse)
async def get_home_feed(
    profile: Profile = Depends(get_profile_from_user),
    db: AsyncSession = Depends(get_db)
):
    service = HomeService(db)
    feed = await service.get_home_feed(profile)
    return feed