from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models._base import Base

T = TypeVar("T", bound=Base)


class BaseSQLAlchemyRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model: T):
        self._session = session
        self._model = model

    async def get_one(self, entity_id: int) -> T | None:
        stmt = select(self._model).where(self._model.id == entity_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: dict[str, Any]) -> T:
        model = self._model(**data)
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return model

    async def update(self, entity_id: int, data: dict[str, Any]) -> T | None:
        stmt = select(self._model).where(self._model.id == entity_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        if model:
            for key, value in data.items():
                setattr(model, key, value)
            await self._session.flush()
            await self._session.refresh(model)
        return model

    async def get_all(self, *args, **kwargs): ...
    async def delete(self, *args, **kwargs): ...
