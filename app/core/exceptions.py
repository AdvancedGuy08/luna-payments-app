from typing import Any


class AppException(Exception):
    def __init__(self, message: str, error_code: str = "UNKNOWN_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class AuthenticationError(AppException):
    def __init__(self):
        super().__init__(message="Authentication failed", error_code="AUTHENTICATION_ERROR")


class NotFoundError(AppException):
    def __init__(self, entity: str, entity_id: Any):
        super().__init__(
            message=f"{entity} with id {entity_id} not found",
            error_code="ENTITY_NOT_FOUND",
        )


class PaymentIdempotencyError(AppException):
    def __init__(self, idempotency_key: str):
        super().__init__(
            f"Payment with idempotency key {idempotency_key} already exists",
            error_code="PAYMENT_IDEMPOTENCY_VIOLATION",
        )


class PaymentProcessingError(AppException):
    def __init__(self, payment_id: int):
        super().__init__(
            f"Payment processing failed for payment id {payment_id}",
            error_code="PAYMENT_PROCESSING_ERROR",
        )
