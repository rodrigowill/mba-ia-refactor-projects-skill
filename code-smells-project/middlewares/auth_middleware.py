"""Authentication and authorization middleware decorators."""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from flask import g, request

from config.constants import ADMIN_USER_ROLE
from middlewares.error_handler import ForbiddenError, UnauthorizedError
from utils.security import verify_auth_token


def require_admin(view_func: Callable[..., Any]) -> Callable[..., Any]:
    """Require a valid Bearer token belonging to an admin user."""

    @wraps(view_func)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise UnauthorizedError("Token de autenticação ausente ou inválido")

        token = auth_header[len("Bearer "):].strip()
        payload = verify_auth_token(token)
        if not payload:
            raise UnauthorizedError("Token de autenticação inválido ou expirado")

        if payload.get("tipo") != ADMIN_USER_ROLE:
            raise ForbiddenError("Acesso restrito a administradores")

        g.current_user = payload
        return view_func(*args, **kwargs)

    return wrapped
