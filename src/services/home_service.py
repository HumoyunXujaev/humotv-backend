from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
from src.models.user import Profile
from src.models.collection import Collection
from src.services.history_service import HistoryService
from src.schemas.home import HomeFeedResponse
from src.schemas.media import MediaResponse

class HomeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.history_service = HistoryService(db)

    async def get_home_feed(self, profile: Profile) -> HomeFeedResponse:
        
        continue_watching = await self.history_service.get_continue_watching(profile, limit=10)
        
        my_list_items = [fav.media for fav in profile.favorites]
        my_list_collection = {
            "id": -1, 
            "name": "Мой список",
            "media_items": my_list_items
        }
        
        collections_result = await self.db.execute(
            select(Collection)
            .options(selectinload(Collection.media_items))
            .limit(5) 
        )
        collections = collections_result.scalars().all()
        
        return HomeFeedResponse(
            continue_watching=continue_watching,
            my_list=[my_list_collection], 
            collections=collections
        )