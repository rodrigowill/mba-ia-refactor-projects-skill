"""Centralized application exceptions and Flask error handling middleware."""

from __future__ import annotations

import logging

from flask import Flask
from werkzeug.exceptions import HTTPException

from utils.responses import error_response

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base application exception with HTTP status code."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ValidationError(AppError):
    """Raised when incoming client input fails validation."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=400)


class UnauthorizedError(AppError):
    """Raised when authentication is missing or invalid."""

    def __init__(self, message: str = "Autenticação necessária") -> None:
        super().__init__(message, status_code=401)


class ForbiddenError(AppError):
    """Raised when the caller lacks permission for an action."""

    def __init__(self, message: str = "Acesso negado") -> None:
        super().__init__(message, status_code=403)


class NotFoundError(AppError):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str = "Recurso não encontrado") -> None:
        super().__init__(message, status_code=404)


class ConflictError(AppError):
    """Raised when an operation violates a uniqueness or integrity constraint."""

    def __init__(self, message: str = "Conflito de dados") -> None:
        super().__init__(message, status_code=409)


def register_error_handlers(app: Flask) -> None:
    """Attach centralized JSON error handlers to the Flask application."""

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        logger.warning("Application error (%s): %s", error.status_code, error.message)
        return error_response(error.message, error.status_code)

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        status_code = error.code or 500
        message = error.description or "Erro na requisição"
        logger.warning("HTTP error (%s): %s", status_code, message)
        return error_response(message, status_code)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        logger.exception("Unexpected internal server error: %s", type(error).__name__)
        return error_response("Erro interno do servidor", 500)
