from fastapi import APIRouter, Depends, Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.core.db import get_db
from src.api.deps import get_current_active_user
from src.models.media import VideoFile
from src.services.streaming_service import StreamingService

router = APIRouter()

@router.get("/{video_file_id}")
async def stream_video_file(
    video_file_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    video_file = await db.get(VideoFile, video_file_id)
    if not video_file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
        
    streaming_service = StreamingService()
    return await streaming_service.stream_video(video_file, request)