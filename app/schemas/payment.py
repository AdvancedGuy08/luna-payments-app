from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.models.payment import CurrencyEnum, StatusEnum


class CreatePaymentRequest(BaseModel):
    amount: Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2, description="Сумма платежа")]
    currency: Annotated[CurrencyEnum, Field(description="Валюта платежа")]
    description: Annotated[str, Field(min_length=1, max_length=255, description="Описание платежа")]
    meta: Annotated[dict[str, Any], Field(description="Метаданные платежа")]
    webhook_url: Annotated[HttpUrl, Field(description="Webhook URL для уведомления о результате")]


class CreatePaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Annotated[int, Field(description="ID платежа")]
    status: Annotated[StatusEnum, Field(description="Статус платежа")]
    created_at: Annotated[datetime, Field(description="Дата создания платежа")]


class PaymentSchema(CreatePaymentRequest, CreatePaymentResponse):
    processed_at: Annotated[datetime | None, Field(None, description="Дата обработки платежа")]
