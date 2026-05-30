from fastapi import APIRouter, Depends

from app.api.v1.depends import authenticate

from .routers.payment import router as payment_router

v1_router = APIRouter(prefix="/v1", dependencies=[Depends(authenticate)])
v1_router.include_router(payment_router)
