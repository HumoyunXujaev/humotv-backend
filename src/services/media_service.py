from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, joinedload
from typing import List, Optional
from src.models.media import Episode, Media, Movie, Series, Genre, MediaType

class MediaService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_media(
        self,
        media_type: MediaType,
        genre_id: Optional[int] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Media]:
        stmt = (
            select(Media)
            .where(Media.media_type == media_type)
            .options(selectinload(Media.genres)) # Эффективно грузим жанры
            .order_by(Media.release_year.desc().nullslast(), Media.title)
            .limit(limit)
            .offset(offset)
        )
        
        if genre_id:
            stmt = stmt.join(Media.genres).where(Genre.id == genre_id)
            
        result = await self.db.execute(stmt)
        return result.scalars().unique().all()

    async def get_movie(self, movie_id: int) -> Movie | None:
        stmt = (
            select(Movie)
            .where(Movie.id == movie_id)
            .options(
                selectinload(Movie.genres),
                selectinload(Movie.video_file)
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_series(self, series_id: int) -> Series | None:
        stmt = (
            select(Series)
            .where(Series.id == series_id)
            .options(
                selectinload(Series.genres),
                selectinload(Series.episodes).options(selectinload(Episode.video_file))
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_genres(self) -> List[Genre]:
        result = await self.db.execute(select(Genre).order_by(Genre.name))
        return result.scalars().all()