"""Cryptographically signed authentication tokens using itsdangerous."""
from flask import current_app
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from config.constants import AUTH_TOKEN_SALT, DEFAULT_TOKEN_MAX_AGE_SECONDS


def _get_serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])


def generate_auth_token(user):
    """Create a signed token containing the authenticated user's identity."""
    serializer = _get_serializer()
    payload = {
        'user_id': user.id,
        'email': user.email,
        'role': user.role,
    }
    return serializer.dumps(payload, salt=AUTH_TOKEN_SALT)


def verify_auth_token(token, max_age=DEFAULT_TOKEN_MAX_AGE_SECONDS):
    """Verify and decode a signed auth token, returning None if invalid/expired."""
    serializer = _get_serializer()
    try:
        return serializer.loads(token, salt=AUTH_TOKEN_SALT, max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None
