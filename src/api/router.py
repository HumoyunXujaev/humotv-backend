from fastapi import APIRouter
from src.api.endpoints import (
    auth, streaming, profiles, media, collections, 
    search, history, home 
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["1. Authentication"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["2. Profiles"])
api_router.include_router(home.router, prefix="/home", tags=["3. Home Feed"])
api_router.include_router(media.router, prefix="/media", tags=["4. Media & Genres"])
api_router.include_router(collections.router, prefix="/collections", tags=["5. Collections & Favorites"])
api_router.include_router(search.router, prefix="/search", tags=["6. Search"])
api_router.include_router(history.router, prefix="/history", tags=["7. Watch History"])
api_router.include_router(streaming.router, prefix="/stream", tags=["8. Streaming"])