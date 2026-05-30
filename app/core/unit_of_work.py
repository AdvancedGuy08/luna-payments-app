from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.outbox import OutboxRepository
from app.repositories.payment import PaymentRepository


class UnitOfWork:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.payment_repository = PaymentRepository(session)
        self.outbox_repository = OutboxRepository(session)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if exc_type:
            await self.session.rollback()
            return False
        await self.session.commit()
        return True
