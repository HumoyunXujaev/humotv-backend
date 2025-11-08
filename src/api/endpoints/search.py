from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.core.db import get_db
from src.api.deps import get_current_active_user
from src.schemas.media import MediaResponse
from src.services.search_service import SearchService

router = APIRouter()

@router.get("/", response_model=List[MediaResponse])
async def search(
    q: str = Query(..., min_length=3, description="Поисковый запрос"),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    service = SearchService(db)
    results = await service.search_media(q)
    return results