from pydantic import AmqpDsn, PostgresDsn, SecretStr, computed_field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_KEY: SecretStr = "very-secret-api-key"
    APP_NAME: str = "PAYMENT API"
    DATABASE_HOST: str = "localhost"
    DATABASE_NAME: str = "payment_db"
    DATABASE_PASSWORD: str = "password"
    DATABASE_PORT: int = 5432
    DATABASE_USER: str = "user"
    DEBUG: bool = False
    RABBIT_HOST: str = "localhost"
    RABBIT_PASSWORD: str = "guest"
    RABBIT_PORT: int = 5672
    RABBIT_USER: str = "guest"

    @computed_field(return_type=PostgresDsn)
    @property
    def DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.DATABASE_USER,
            password=self.DATABASE_PASSWORD,
            host=self.DATABASE_HOST,
            port=self.DATABASE_PORT,
            path=self.DATABASE_NAME,
        )

    @computed_field(return_type=AmqpDsn)
    @property
    def RABBITMQ_URI(self) -> AmqpDsn:
        return AmqpDsn.build(
            scheme="amqp",
            username=self.RABBIT_USER,
            password=self.RABBIT_PASSWORD,
            host=self.RABBIT_HOST,
            port=self.RABBIT_PORT,
        )


settings = Settings()
