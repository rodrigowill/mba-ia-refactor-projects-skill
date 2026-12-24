"""Centralized domain exceptions and Flask error handling middleware."""
import logging
from flask import jsonify
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import HTTPException

from database import db

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base application error mapped to a structured JSON HTTP response."""

    status_code = 500
    default_message = 'Erro interno do servidor'

    def __init__(self, message=None, status_code=None):
        super().__init__(message or self.default_message)
        self.message = message or self.default_message
        if status_code is not None:
            self.status_code = status_code


class ValidationError(AppError):
    status_code = 400
    default_message = 'Dados inválidos'


class AuthenticationError(AppError):
    status_code = 401
    default_message = 'Credenciais inválidas'


class ForbiddenError(AppError):
    status_code = 403
    default_message = 'Acesso negado'


class NotFoundError(AppError):
    status_code = 404
    default_message = 'Recurso não encontrado'


class ConflictError(AppError):
    status_code = 409
    default_message = 'Conflito de dados'


def register_error_handlers(app):
    """Attach centralized JSON error handlers to the Flask application."""

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify({'error': error.message}), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        status_code = error.code or 500
        message = error.description if status_code < 500 else 'Erro interno do servidor'
        return jsonify({'error': message}), status_code

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        db.session.rollback()
        logger.warning('Database integrity error: %s', error.orig)
        return jsonify({'error': 'Violação de integridade dos dados'}), 409

    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(error):
        db.session.rollback()
        logger.exception('Database error occurred')
        return jsonify({'error': 'Erro ao acessar o banco de dados'}), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        db.session.rollback()
        logger.exception('Unhandled exception occurred')
        return jsonify({'error': 'Erro interno do servidor'}), 500
