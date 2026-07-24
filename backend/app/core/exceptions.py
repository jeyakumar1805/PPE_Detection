"""Custom exception types used across services/repositories.
Caught centrally by core/error_handlers.py and converted into the
standard {"error": {code, message, details}} response shape."""


class AppException(Exception):
    code = "APP_ERROR"
    status_code = 500

    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class NotFoundError(AppException):
    code = "NOT_FOUND"
    status_code = 404


class ValidationError(AppException):
    code = "VALIDATION_ERROR"
    status_code = 422


class AuthenticationError(AppException):
    code = "AUTHENTICATION_ERROR"
    status_code = 401


class AuthorizationError(AppException):
    code = "AUTHORIZATION_ERROR"
    status_code = 403
