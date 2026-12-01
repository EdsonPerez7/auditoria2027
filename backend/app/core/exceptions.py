"""Excepciones de dominio y aplicacion desacopladas del framework HTTP."""


class AppException(Exception):
    def __init__(self, message: str, code: str = "APP_ERROR", status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class NotFoundError(AppException):
    def __init__(self, message: str, code: str = "NOT_FOUND"):
        super().__init__(message=message, code=code, status_code=404)


class ConflictError(AppException):
    def __init__(self, message: str, code: str = "CONFLICT"):
        super().__init__(message=message, code=code, status_code=409)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Credenciales invalidas o token expirado", code: str = "UNAUTHORIZED"):
        super().__init__(message=message, code=code, status_code=401)


class ForbiddenError(AppException):
    def __init__(self, message: str = "No tiene permisos suficientes", code: str = "FORBIDDEN"):
        super().__init__(message=message, code=code, status_code=403)


class ExternalGatewayError(AppException):
    def __init__(self, message: str, code: str = "EXTERNAL_GATEWAY_ERROR"):
        super().__init__(message=message, code=code, status_code=502)


class DomainValidationError(AppException):
    def __init__(self, message: str, code: str = "DOMAIN_VALIDATION_ERROR"):
        super().__init__(message=message, code=code, status_code=422)

