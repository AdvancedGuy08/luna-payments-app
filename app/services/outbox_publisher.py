import asyncio
import logging
from datetime import datetime, timezone

from faststream.rabbit import RabbitBroker

from app.constants import DEAD_LETTER_EXCHANGE, DEAD_LETTER_QUEUE, PAYMENTS_EXCHANGE, PAYMENTS_NEW_QUEUE
from app.core.database import async_session_maker
from app.core.settings import settings
from app.core.unit_of_work import UnitOfWork

logger = logging.getLogger(__name__)


class OutboxPublisher:
    def __init__(self):
        self.broker = RabbitBroker(url=settings.RABBITMQ_URI.encoded_string())
        self._task = None

    async def connect(self):
        await self.broker.connect()

        exchange = await self.broker.declare_exchange(PAYMENTS_EXCHANGE)
        dlx_exchange = await self.broker.declare_exchange(DEAD_LETTER_EXCHANGE)

        queue = await self.broker.declare_queue(PAYMENTS_NEW_QUEUE)
        await queue.bind(exchange, routing_key=PAYMENTS_NEW_QUEUE.name)

        dlq = await self.broker.declare_queue(DEAD_LETTER_QUEUE)
        await dlq.bind(dlx_exchange, routing_key=DEAD_LETTER_QUEUE.name)

        logger.info("Outbox publisher connected to RabbitMQ")

    async def publish(self):
        while True:
            try:
                async with async_session_maker() as session:
                    async with UnitOfWork(session) as uow:
                        records = await uow.outbox_repository.get_all_not_sent()

                        for record in records:
                            try:
                                await self.broker.publish(
                                    str(record.payload["payment_id"]).encode(),
                                    exchange=PAYMENTS_EXCHANGE,
                                    queue=PAYMENTS_NEW_QUEUE,
                                    content_type="text/plain",
                                    message_id=str(record.id),
                                )
                                record.sent = True
                                record.sent_at = datetime.now(timezone.utc)
                                logger.info(
                                    f"Published outbox record {record.id} for payment {record.payload['payment_id']}"
                                )
                            except Exception as e:
                                logger.error(f"Error publishing outbox record {record.id}: {e}")
            except Exception as e:
                logger.error(f"Error fetching outbox records: {e}")

            await asyncio.sleep(5)

    async def start(self):
        await self.connect()
        self._task = asyncio.create_task(self.publish())

    async def stop(self):
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        await self.broker.stop()


outbox_publisher = OutboxPublisher()
