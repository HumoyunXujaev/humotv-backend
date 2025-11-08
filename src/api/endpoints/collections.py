from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from sqlalchemy.orm import selectinload

from src.core.db import get_db
from src.api.deps import get_current_active_user, get_profile_from_user
from src.models.collection import Collection, UserFavorite
from src.models.media import Media
from src.models.user import Profile
from src.schemas.collection import CollectionResponse, FavoriteCreate
from src.schemas.media import MediaResponse

router = APIRouter()

@router.get("/", response_model=List[CollectionResponse])
async def list_collections(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    result = await db.execute(select(Collection))
    return result.scalars().all()

@router.get("/{collection_id}", response_model=CollectionResponse)
async def get_collection(
    collection_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    collection = await db.get(Collection, collection_id)
    if not collection:
        raise HTTPException(status_code=404, detail="Collection not found")
    return collection


@router.post(
    "/profiles/{profile_id}/favorites/", 
    response_model=MediaResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_to_favorites(
    favorite_in: FavoriteCreate,
    profile: Profile = Depends(get_profile_from_user),
    db: AsyncSession = Depends(get_db)
):
    media = await db.get(Media, favorite_in.media_id)
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
        
    existing = await db.get(UserFavorite, (profile.id, favorite_in.media_id))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Item is already in favorites"
        )

    favorite = UserFavorite(profile_id=profile.id, media_id=favorite_in.media_id)
    db.add(favorite)
    await db.flush() # flush нужен, чтобы получить id, если бы он был
    
    return media

@router.get("/profiles/{profile_id}/favorites/", response_model=List[MediaResponse])
async def get_favorites(
    profile: Profile = Depends(get_profile_from_user),
    db: AsyncSession = Depends(get_db)
):
    # Загружаем профиль со связанными 'favorites', а в них 'media'
    stmt = (
        select(UserFavorite)
        .where(UserFavorite.profile_id == profile.id)
        .options(selectinload(UserFavorite.media))
    )
    result = await db.execute(stmt)
    favorites = result.scalars().all()
    
    # Возвращаем список Media, а не UserFavorite
    return [fav.media for fav in favorites]

@router.delete(
    "/profiles/{profile_id}/favorites/{media_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def remove_from_favorites(
    media_id: int,
    profile: Profile = Depends(get_profile_from_user),
    db: AsyncSession = Depends(get_db)
):
    favorite = await db.get(UserFavorite, (profile.id, media_id))
    if favorite:
        await db.delete(favorite)
        # await db.flush() # Не обязательно, т.к. get_db() сделает commit
        return
    else:
        # Если пытаемся удалить то, чего нет, это не ошибка (idempotency)
        return