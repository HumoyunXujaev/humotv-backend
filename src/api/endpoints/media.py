from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Union

from src.core.db import get_db
from src.api.deps import get_current_active_user
from src.models.media import MediaType
from src.schemas.media import MovieResponse, SeriesResponse, MediaResponse, GenreResponse
from src.services.media_service import MediaService

router = APIRouter()

@router.get("/genres/", response_model=List[GenreResponse])
async def list_genres(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    service = MediaService(db)
    return await service.list_genres()

@router.get("/movies/", response_model=List[MediaResponse])
async def list_movies(
    genre_id: Optional[int] = Query(None, description="Фильтр по ID жанра"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    service = MediaService(db)
    media_list = await service.list_media(MediaType.MOVIE, genre_id, limit, offset)
    return media_list

@router.get("/series/", response_model=List[MediaResponse])
async def list_series(
    genre_id: Optional[int] = Query(None, description="Фильтр по ID жанра"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    service = MediaService(db)
    media_list = await service.list_media(MediaType.SERIES, genre_id, limit, offset)
    return media_list

@router.get("/movies/{movie_id}", response_model=MovieResponse)
async def get_movie_details(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    service = MediaService(db)
    movie = await service.get_movie(movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie

@router.get("/series/{series_id}", response_model=SeriesResponse)
async def get_series_details(
    series_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_active_user)
):
    service = MediaService(db)
    series = await service.get_series(series_id)
    if not series:
        raise HTTPException(status_code=404, detail="Series not found")
    return series