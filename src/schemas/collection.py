from pydantic import BaseModel
from typing import List, Optional
from src.schemas.media import MediaResponse

class CollectionResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    media_items: List[MediaResponse] = []

    class Config:
        from_attributes = True

class FavoriteCreate(BaseModel):
    media_id: int