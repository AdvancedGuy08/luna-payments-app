from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment import Payment
from app.repositories._base import BaseSQLAlchemyRepository


class PaymentRepository(BaseSQLAlchemyRepository[Payment]):
    def __init__(self, session: AsyncSession, model=Payment):
        super().__init__(session, model)

    async def get_id_by_idempotency_key(self, idempotency_key: str) -> int | None:
        stmt = select(Payment.id).where(Payment.idempotency_key == idempotency_key)
        result = await self._session.execute(stmt)
        return result.scalars().first()
