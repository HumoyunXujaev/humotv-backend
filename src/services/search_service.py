from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import func, or_
from typing import List
from src.models.media import Media

class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search_media(
        self, query: str, limit: int = 20
    ) -> List[Media]:
        """
        Выполняет полнотекстовый поиск по ts_vector.
        'simple' - это конфигурация PostgreSQL FTS.
        'websearch_to_tsquery' - удобная функция, которая
        превращает "Humo TV" в "Humo & TV".
        """
        
        ts_query = func.websearch_to_tsquery('simple', query)
        
        stmt = (
            select(Media)
            .where(
                Media.ts_vector.match(ts_query, postgresql_regconfig='simple')
            )
            .order_by(
                func.ts_rank(Media.ts_vector, ts_query).desc()
            )
            .limit(limit)
        )
        
        result = await self.db.execute(stmt)
        return result.scalars().all()