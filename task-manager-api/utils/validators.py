"""Reusable payload and query-parameter validators."""
import re

from config.constants import (
    DEFAULT_CATEGORY_COLOR,
    DEFAULT_PRIORITY,
    DEFAULT_TASK_STATUS,
    DEFAULT_USER_ROLE,
    EMAIL_PATTERN,
    HEX_COLOR_PATTERN,
    MAX_CATEGORY_DESCRIPTION_LENGTH,
    MAX_CATEGORY_NAME_LENGTH,
    MAX_PRIORITY,
    MAX_TITLE_LENGTH,
    MAX_USER_EMAIL_LENGTH,
    MAX_USER_NAME_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_PRIORITY,
    MIN_TITLE_LENGTH,
    VALID_TASK_STATUSES,
    VALID_USER_ROLES,
)
from middlewares.error_handler import ValidationError
from utils.helpers import parse_date

_EMAIL_REGEX = re.compile(EMAIL_PATTERN)
_HEX_COLOR_REGEX = re.compile(HEX_COLOR_PATTERN)


def require_json_body(request_obj):
    """Extract and validate a JSON object body from a Flask request."""
    payload = request_obj.get_json(silent=True)
    if not isinstance(payload, dict) or not payload:
        raise ValidationError('Dados inválidos')
    return payload


def validate_positive_int_param(raw_value, field_name):
    """Validate an optional positive integer query parameter."""
    if raw_value is None or raw_value == '':
        return None
    try:
        parsed = int(raw_value)
    except (TypeError, ValueError):
        raise ValidationError(f'Parâmetro "{field_name}" deve ser um número inteiro válido')
    if parsed <= 0:
        raise ValidationError(f'Parâmetro "{field_name}" deve ser um inteiro positivo')
    return parsed


def _validate_positive_int_field(value, field_name):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValidationError(f'Campo "{field_name}" deve ser um inteiro positivo')
    return value


def _validate_email(email):
    if not isinstance(email, str) or not email.strip():
        raise ValidationError('Email é obrigatório')
    cleaned = email.strip()
    if len(cleaned) > MAX_USER_EMAIL_LENGTH or not _EMAIL_REGEX.match(cleaned):
        raise ValidationError('Email inválido')
    return cleaned


def _validate_password(password):
    if not isinstance(password, str) or not password:
        raise ValidationError('Senha é obrigatória')
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres'
        )
    return password


def _validate_role(role):
    if not isinstance(role, str) or role not in VALID_USER_ROLES:
        raise ValidationError('Role inválido')
    return role


def validate_user_payload(payload, is_update=False):
    """Validate user creation or update payload and return normalized fields."""
    validated = {}

    if not is_update or 'name' in payload:
        name = payload.get('name')
        if not isinstance(name, str) or not name.strip():
            raise ValidationError('Nome é obrigatório')
        cleaned_name = name.strip()
        if len(cleaned_name) > MAX_USER_NAME_LENGTH:
            raise ValidationError('Nome muito longo')
        validated['name'] = cleaned_name

    if not is_update or 'email' in payload:
        validated['email'] = _validate_email(payload.get('email'))

    if not is_update or 'password' in payload:
        validated['password'] = _validate_password(payload.get('password'))

    if 'role' in payload:
        validated['role'] = _validate_role(payload.get('role'))
    elif not is_update:
        validated['role'] = DEFAULT_USER_ROLE

    if 'active' in payload:
        active = payload.get('active')
        if not isinstance(active, bool):
            raise ValidationError('Campo "active" deve ser booleano')
        validated['active'] = active

    return validated


def validate_login_payload(payload):
    """Validate login credentials payload."""
    email = payload.get('email')
    password = payload.get('password')
    if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:
        raise ValidationError('Email e senha são obrigatórios')
    return email.strip(), password


def _validate_title(title):
    if not isinstance(title, str) or not title.strip():
        raise ValidationError('Título é obrigatório')
    cleaned = title.strip()
    if len(cleaned) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    return cleaned


def _validate_priority(priority):
    if isinstance(priority, bool) or not isinstance(priority, int):
        raise ValidationError(
            f'Prioridade deve ser um número inteiro entre {MIN_PRIORITY} e {MAX_PRIORITY}'
        )
    if not (MIN_PRIORITY <= priority <= MAX_PRIORITY):
        raise ValidationError(
            f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}'
        )
    return priority


def _validate_status(status):
    if not isinstance(status, str) or status not in VALID_TASK_STATUSES:
        raise ValidationError('Status inválido')
    return status


def _validate_tags(tags):
    if tags is None:
        return None
    if isinstance(tags, list):
        if not all(isinstance(tag, str) for tag in tags):
            raise ValidationError('Tags devem ser strings')
        cleaned = [tag.strip() for tag in tags if tag.strip()]
        return ','.join(cleaned) if cleaned else None
    if isinstance(tags, str):
        cleaned = ','.join(part.strip() for part in tags.split(',') if part.strip())
        return cleaned or None
    raise ValidationError('Tags devem ser uma lista ou string')


def validate_task_payload(payload, is_update=False):
    """Validate task creation or update payload and return normalized fields."""
    validated = {}

    if not is_update or 'title' in payload:
        validated['title'] = _validate_title(payload.get('title'))

    if 'description' in payload:
        description = payload.get('description')
        if description is not None and not isinstance(description, str):
            raise ValidationError('Descrição deve ser texto')
        validated['description'] = description
    elif not is_update:
        validated['description'] = ''

    if 'status' in payload:
        validated['status'] = _validate_status(payload.get('status'))
    elif not is_update:
        validated['status'] = DEFAULT_TASK_STATUS

    if 'priority' in payload:
        validated['priority'] = _validate_priority(payload.get('priority'))
    elif not is_update:
        validated['priority'] = DEFAULT_PRIORITY

    if 'user_id' in payload:
        validated['user_id'] = _validate_positive_int_field(
            payload.get('user_id'), 'user_id'
        )
    elif not is_update:
        validated['user_id'] = None

    if 'category_id' in payload:
        validated['category_id'] = _validate_positive_int_field(
            payload.get('category_id'), 'category_id'
        )
    elif not is_update:
        validated['category_id'] = None

    if 'due_date' in payload:
        raw_due_date = payload.get('due_date')
        if raw_due_date is None or raw_due_date == '':
            validated['due_date'] = None
        else:
            parsed_due_date = parse_date(raw_due_date)
            if parsed_due_date is None:
                raise ValidationError('Formato de data inválido. Use YYYY-MM-DD')
            validated['due_date'] = parsed_due_date

    if 'tags' in payload:
        validated['tags'] = _validate_tags(payload.get('tags'))

    return validated


def validate_category_payload(payload, is_update=False):
    """Validate category creation or update payload and return normalized fields."""
    validated = {}

    if not is_update or 'name' in payload:
        name = payload.get('name')
        if not isinstance(name, str) or not name.strip():
            raise ValidationError('Nome é obrigatório')
        cleaned_name = name.strip()
        if len(cleaned_name) > MAX_CATEGORY_NAME_LENGTH:
            raise ValidationError('Nome da categoria muito longo')
        validated['name'] = cleaned_name

    if 'description' in payload:
        description = payload.get('description')
        if description is not None and not isinstance(description, str):
            raise ValidationError('Descrição deve ser texto')
        if isinstance(description, str) and len(description) > MAX_CATEGORY_DESCRIPTION_LENGTH:
            raise ValidationError('Descrição da categoria muito longa')
        validated['description'] = description
    elif not is_update:
        validated['description'] = ''

    if 'color' in payload:
        color = payload.get('color')
        if not isinstance(color, str) or not _HEX_COLOR_REGEX.match(color):
            raise ValidationError('Cor inválida. Use formato hexadecimal #RRGGBB')
        validated['color'] = color
    elif not is_update:
        validated['color'] = DEFAULT_CATEGORY_COLOR

    return validated
