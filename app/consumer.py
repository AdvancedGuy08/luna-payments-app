import asyncio
import logging
import random
from datetime import datetime, timezone

import httpx
from faststream import FastStream
from faststream.rabbit import RabbitBroker, RabbitMessage
from faststream.rabbit.broker.registrator import AckPolicy

from app.constants import DEAD_LETTER_EXCHANGE, DEAD_LETTER_QUEUE, PAYMENTS_EXCHANGE, PAYMENTS_NEW_QUEUE
from app.core.database import async_session_maker
from app.core.settings import settings
from app.core.unit_of_work import UnitOfWork
from app.models.payment import StatusEnum

MAX_PROCESSING_ATTEMPTS = 3

broker = RabbitBroker(url=settings.RABBITMQ_URI.encoded_string())
app = FastStream(broker)

logger = logging.getLogger(__name__)


@broker.subscriber(
    queue=PAYMENTS_NEW_QUEUE,
    exchange=PAYMENTS_EXCHANGE,
    ack_policy=AckPolicy.MANUAL,
)
async def process_payment(msg: RabbitMessage):
    payment_id = parse_payment_id_from_message(msg)
    if payment_id is None:
        await msg.reject()
        return

    attempts = int(msg.headers.get("x-attempts", 0)) if msg.headers else 0
    try:
        async with async_session_maker() as session:
            async with UnitOfWork(session) as uow:
                payment = await uow.payment_repository.get_one(payment_id)
                if not payment or payment.status != StatusEnum.pending:
                    await msg.ack()
                    return

                await asyncio.sleep(random.randint(2, 5))
                if random.random() < 0.1:
                    raise Exception("Simulated processing error")

                payment.status = StatusEnum.succeeded
                payment.processed_at = datetime.now(timezone.utc)

        success = await send_webhook(payment.webhook_url, payment_id, payment.status)
        if not success:
            logger.warning(
                f"Webhook for payment {payment_id} failed after retries, but payment processing is complete."
            )
        await msg.ack()
    except Exception as error:
        next_attempt = attempts + 1
        if next_attempt < MAX_PROCESSING_ATTEMPTS:
            backoff = 2**attempts
            logger.warning(
                f"Payment {payment_id} processing failed on attempt {next_attempt}: {error}. Retrying after {backoff}s",
                payment_id,
                next_attempt,
                error,
                backoff,
            )
            await asyncio.sleep(backoff)
            await broker.publish(
                message=str(payment_id).encode(),
                exchange=PAYMENTS_EXCHANGE,
                queue=PAYMENTS_NEW_QUEUE,
                headers={"x-attempts": next_attempt},
                content_type="text/plain",
            )
            await msg.ack()
        else:
            logger.error(
                f"Payment {payment_id} failed after {next_attempt} attempts and will be routed to DLQ: {error}"
            )
            await msg.reject()


@broker.subscriber(
    queue=DEAD_LETTER_QUEUE,
    exchange=DEAD_LETTER_EXCHANGE,
    ack_policy=AckPolicy.MANUAL,
)
async def dlq_handler(msg: RabbitMessage):
    payment_id = parse_payment_id_from_message(msg)
    if payment_id is None:
        await msg.reject()
        return

    async with UnitOfWork(async_session_maker()) as uow:
        payment = await uow.payment_repository.get_one(payment_id)
        if payment:
            payment.status = StatusEnum.failed
            payment.processed_at = datetime.now(timezone.utc)

    if payment:
        await send_webhook(payment.webhook_url, payment_id, payment.status)
    await msg.ack()


async def send_webhook(url: str, payment_id: int, status: StatusEnum) -> bool:
    attempts = 3
    delay = 1
    for attempt in range(1, attempts + 1):
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                payload = {"payment_id": payment_id, "status": status.value}
                response = await client.post(url, json=payload)
                response.raise_for_status()
                logger.info(f"Successfully sent webhook for payment {payment_id} to {url}")
                return True
        except Exception as e:
            logger.error(f"Webhook attempt {attempt} failed for payment {payment_id} to {url}: {e}")
            if attempt < attempts:
                await asyncio.sleep(delay)
                delay *= 2

    logger.error(f"Webhook ultimately failed after {attempts} attempts for payment {payment_id} to {url}")
    return False


def parse_payment_id_from_message(msg: RabbitMessage) -> int | None:
    try:
        return int(msg.body.decode().strip())
    except ValueError:
        logger.error(f"Invalid payment id message body: {msg.body}")
        return None


if __name__ == "__main__":
    asyncio.run(app.run())
