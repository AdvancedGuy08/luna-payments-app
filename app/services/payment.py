from app.core.exceptions import NotFoundError, PaymentIdempotencyError
from app.core.unit_of_work import UnitOfWork
from app.schemas.outbox import OutboxPayloadSchema
from app.schemas.payment import (
    CreatePaymentRequest,
    CreatePaymentResponse,
    PaymentSchema,
)


class PaymentService:
    def __init__(self, unit_of_work: UnitOfWork):
        self.uow = unit_of_work

    async def create_payment(self, idempotency_key: str, data: CreatePaymentRequest) -> CreatePaymentResponse:
        await self._check_idempotency(idempotency_key)

        async with self.uow:
            payment_data = {**data.model_dump(mode="json"), "idempotency_key": idempotency_key}
            payment = await self.uow.payment_repository.create(payment_data)

            outbox_payload = OutboxPayloadSchema(
                payment_id=payment.id,
                amount=payment.amount,
                currency=payment.currency,
                status=payment.status,
                webhook_url=payment.webhook_url,
            )
            await self.uow.outbox_repository.create(
                {
                    "event_type": "payments.new",
                    "payload": outbox_payload.model_dump(mode="json"),
                }
            )

            return CreatePaymentResponse.model_validate(payment)

    async def _check_idempotency(self, idempotency_key: str) -> None:
        payment_id = await self.uow.payment_repository.get_id_by_idempotency_key(idempotency_key)
        if payment_id is not None:
            raise PaymentIdempotencyError(idempotency_key)

    async def get_payment(self, payment_id: int) -> PaymentSchema:
        model = await self.uow.payment_repository.get_one(payment_id)
        if model is None:
            raise NotFoundError("Payment", payment_id)
        return PaymentSchema.model_validate(model)
