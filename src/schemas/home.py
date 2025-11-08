from pydantic import BaseModel
from typing import List
from src.schemas.collection import CollectionResponse
from src.schemas.history import WatchHistoryResponse

class HomeFeedResponse(BaseModel):
    continue_watching: List[WatchHistoryResponse]
    my_list: List[CollectionResponse] 
    collections: List[CollectionResponse]