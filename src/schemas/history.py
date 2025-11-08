from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from src.schemas.media import MediaResponse, EpisodeResponse

class WatchHistoryCreate(BaseModel):
    media_id: int
    episode_id: Optional[int] = None 
    progress_seconds: float = Field(..., ge=0)

class WatchHistoryResponse(BaseModel):
    progress_seconds: float
    last_watched: datetime
    media: MediaResponse
    episode: Optional[EpisodeResponse] = None 

    class Config:
        from_attributes = True