from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AuthenticationError
from app.core.settings import settings
from app.core.unit_of_work import UnitOfWork
from app.services.payment import PaymentService


def authenticate(x_api_key: Annotated[str, Header()] = None) -> None:
    if x_api_key != settings.API_KEY.get_secret_value():
        raise AuthenticationError()


SessionDep = Annotated[AsyncSession, Depends(get_db)]


def get_unit_of_work(session: SessionDep) -> UnitOfWork:
    return UnitOfWork(session)


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_unit_of_work)]


def get_payment_service(uow: UnitOfWorkDep) -> PaymentService:
    return PaymentService(uow)


PaymentServiceDep = Annotated[PaymentService, Depends(get_payment_service)]
