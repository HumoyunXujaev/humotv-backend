from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.core.db import get_db
from src.api.deps import get_profile_from_user
from src.models.user import Profile
from src.schemas.history import WatchHistoryCreate, WatchHistoryResponse
from src.services.history_service import HistoryService

router = APIRouter()

@router.post(
    "/profiles/{profile_id}/history/",
    response_model=WatchHistoryResponse
)
async def log_progress(
    history_in: WatchHistoryCreate,
    profile: Profile = Depends(get_profile_from_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Залогировать прогресс просмотра (вызывается плеером каждые N секунд).
    """
    service = HistoryService(db)
    try:
        history = await service.log_watch_progress(profile, history_in)
        return history
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get(
    "/profiles/{profile_id}/history/",
    response_model=List[WatchHistoryResponse]
)
async def get_continue_watching_list(
    profile: Profile = Depends(get_profile_from_user),
    db: AsyncSession = Depends(get_db)
):
    service = HistoryService(db)
    history_list = await service.get_continue_watching(profile, limit=20)
    return history_list