from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Numeric
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.models._base import Base


class CurrencyEnum(StrEnum):
    rub = "RUB"
    usd = "USD"
    eur = "EUR"


class StatusEnum(StrEnum):
    pending = "pending"
    succeeded = "succeeded"
    failed = "failed"


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (CheckConstraint("amount > 0", name="check_amount_positive"),)

    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, comment="Сумма")
    currency: Mapped[CurrencyEnum] = mapped_column(nullable=False, comment="Валюта")
    description: Mapped[str] = mapped_column(nullable=False, comment="Описание")
    meta: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, comment="Метаданные")
    status: Mapped[StatusEnum] = mapped_column(
        default=StatusEnum.pending,
        server_default=StatusEnum.pending.name,
        nullable=False,
        comment="Статус",
    )
    idempotency_key: Mapped[str] = mapped_column(
        unique=True, nullable=False, comment="Уникальный ключ для защиты от дублей"
    )
    webhook_url: Mapped[str] = mapped_column(nullable=False, comment="URL для уведомления о результате")
    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="Время обработки платежа"
    )
