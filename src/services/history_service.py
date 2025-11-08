from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy import desc, and_, func, column
from sqlalchemy.dialects.postgresql import insert
from typing import List
import datetime

from src.models.user import Profile
from src.models.history import WatchHistory
from src.models.media import Media, Episode, MediaType
from src.schemas.history import WatchHistoryCreate

class HistoryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log_watch_progress(
        self, profile: Profile, history_in: WatchHistoryCreate
    ) -> WatchHistory:
        media = await self.db.get(Media, history_in.media_id)
        if not media:
            raise ValueError("Media not found")
        
        episode_id = history_in.episode_id
        
        if media.media_type == MediaType.SERIES and not episode_id:
            raise ValueError("episode_id is required for series")
        if media.media_type == MediaType.MOVIE and episode_id:
            raise ValueError("episode_id must be null for movies")

        if episode_id:
            episode = await self.db.get(Episode, episode_id)
            if not episode or episode.series_id != media.id:
                raise ValueError("Episode not found or does not belong to the series")

        index_elements = ['profile_id', 'media_id', 'episode_id']
        
        values = {
            "profile_id": profile.id,
            "media_id": history_in.media_id,
            "episode_id": episode_id,
            "progress_seconds": history_in.progress_seconds
            # `last_watched` должен обновиться автоматически
        }
        
        # Создаем запрос
        stmt = (
            insert(WatchHistory)
            .values(**values)
            .on_conflict_do_update(
                index_elements=index_elements,
                # Поля, которые нужно обновить при конфликте
                set_={
                    "progress_seconds": history_in.progress_seconds,
                    "last_watched": func.now() # Явно обновляем last_watched
                }
            )
            .returning(WatchHistory) # Возвращаем вставленную/обновленную строку
            .options(
                # Сразу загружаем связи, чтобы вернуть полный объект
                selectinload(WatchHistory.media),
                selectinload(WatchHistory.episode)
            )
        )
        
        result = await self.db.execute(stmt)
        history = result.scalar_one()
        
        return history


    async def get_continue_watching(
        self, profile: Profile, limit: int = 10
    ) -> List[WatchHistory]:
        """
        Получает список "Продолжить просмотр".
        
        ИСПРАВЛЕНИЕ (БАГ С ДУБЛИКАТАМИ):
        Мы должны возвращать только *последний* просмотренный эпизод
        *для каждого сериала (media_id)*.
        Мы используем `row_number()` (CTE), чтобы ранжировать
        просмотры для каждого media_id и взять только #1.
        """

        # 1. Создаем Common Table Expression (CTE)
        # Ранжируем все просмотры для профиля:
        # partition_by=WatchHistory.media_id -> группируем по сериалу
        # order_by=WatchHistory.last_watched.desc() -> самый свежий = 1
        ranked_history_cte = (
            select(
                WatchHistory.id.label('id'),
                func.row_number().over(
                    partition_by=WatchHistory.media_id,
                    order_by=WatchHistory.last_watched.desc()
                ).label('rn')
            )
            .where(WatchHistory.profile_id == profile.id)
        ).cte('ranked_history')

        # 2. Выбираем из WatchHistory, соединяя с CTE
        # и берем только те, у которых ранг (rn) = 1
        stmt = (
            select(WatchHistory)
            .join(
                ranked_history_cte,
                WatchHistory.id == ranked_history_cte.c.id
            )
            .where(ranked_history_cte.c.rn == 1)
            .options(
                selectinload(WatchHistory.media),
                selectinload(WatchHistory.episode).selectinload(Episode.video_file)
            )
            .order_by(WatchHistory.last_watched.desc())
            .limit(limit)
        )
        
        result = await self.db.execute(stmt)
        return result.scalars().all()