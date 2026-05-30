from decimal import Decimal

from pydantic import BaseModel, HttpUrl

from app.models.payment import CurrencyEnum, StatusEnum


class OutboxPayloadSchema(BaseModel):
    payment_id: int
    amount: Decimal
    currency: CurrencyEnum
    status: StatusEnum
    webhook_url: HttpUrl
