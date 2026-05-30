from typing import Annotated

from fastapi import APIRouter, Header, status

from app.api.v1.depends import PaymentServiceDep
from app.schemas.payment import (
    CreatePaymentRequest,
    CreatePaymentResponse,
    PaymentSchema,
)

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def create_payment(
    idempotency_key: Annotated[str, Header()],
    data: CreatePaymentRequest,
    payment_service: PaymentServiceDep,
) -> CreatePaymentResponse:
    return await payment_service.create_payment(idempotency_key, data)


@router.get("/{payment_id}")
async def get_payment(payment_id: int, payment_service: PaymentServiceDep) -> PaymentSchema:
    return await payment_service.get_payment(payment_id)
