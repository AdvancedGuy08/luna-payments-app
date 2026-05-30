from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.outbox import Outbox
from app.repositories._base import BaseSQLAlchemyRepository


class OutboxRepository(BaseSQLAlchemyRepository[Outbox]):
    def __init__(self, session: AsyncSession, model=Outbox):
        super().__init__(session, model)

    async def get_all_not_sent(self) -> list[Outbox]:
        stmt = select(self._model).where(self._model.sent == False).limit(100).with_for_update(skip_locked=True)
        result = await self._session.execute(stmt)
        return result.scalars().all()
