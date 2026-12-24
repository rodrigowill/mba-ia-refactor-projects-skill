"""Password hashing and signed token utilities using Flask-bundled libraries."""

from __future__ import annotations

from typing import Any, Optional

from flask import current_app
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from config.constants import PASSWORD_HASH_METHOD, TOKEN_MAX_AGE_SECONDS, TOKEN_SALT


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using salted PBKDF2-HMAC-SHA256."""
    return generate_password_hash(plain_password, method=PASSWORD_HASH_METHOD)


def verify_password(password_hash: str, plain_password: str) -> bool:
    """Verify a plaintext password against a stored password hash."""
    return check_password_hash(password_hash, plain_password)


def _get_serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def generate_auth_token(usuario_id: int, email: str, tipo: str) -> str:
    """Generate a cryptographically signed, time-limited authentication token."""
    serializer = _get_serializer()
    return serializer.dumps({"usuario_id": usuario_id, "email": email, "tipo": tipo})


def verify_auth_token(token: str) -> Optional[dict[str, Any]]:
    """Verify a signed authentication token and return its payload or None."""
    serializer = _get_serializer()
    try:
        payload = serializer.loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
    except (BadSignature, SignatureExpired):
        return None
    return payload if isinstance(payload, dict) else None
