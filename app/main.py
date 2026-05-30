from contextlib import asynccontextmanager
from logging import getLogger

from fastapi import FastAPI

from app.api import include_routers
from app.api.handle_exceptions import register_exceptions
from app.core.settings import settings
from app.services.outbox_publisher import outbox_publisher

logger = getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME}")
    await outbox_publisher.start()
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")
    await outbox_publisher.stop()


def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)
    include_routers(app)
    register_exceptions(app)

    return app


app = create_app()
