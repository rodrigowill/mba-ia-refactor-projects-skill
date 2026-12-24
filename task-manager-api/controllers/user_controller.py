"""User and authentication controller."""
import logging
from flask import jsonify

from database import db
from middlewares.error_handler import (
    AuthenticationError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
)
from models.task import Task
from models.user import User
from utils.auth import generate_auth_token
from utils.helpers import utc_now
from utils.validators import (
    require_json_body,
    validate_login_payload,
    validate_user_payload,
)

logger = logging.getLogger(__name__)


def list_users():
    rows = User.list_with_task_counts()
    result = [
        {**user.to_dict(), 'task_count': task_count}
        for user, task_count in rows
    ]
    return jsonify(result), 200


def get_user(user_id):
    user = User.find_by_id_with_tasks(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')

    response = user.to_dict()
    response['tasks'] = [task.to_dict() for task in user.tasks]
    return jsonify(response), 200


def create_user(request_obj):
    payload = require_json_body(request_obj)
    validated = validate_user_payload(payload, is_update=False)

    if User.find_by_email(validated['email']) is not None:
        raise ConflictError('Email já cadastrado')

    user = User(
        name=validated['name'],
        email=validated['email'],
        role=validated['role'],
        active=validated.get('active', True),
    )
    user.set_password(validated['password'])

    db.session.add(user)
    db.session.commit()
    logger.info('User created: id=%s role=%s', user.id, user.role)
    return jsonify(user.to_dict()), 201


def update_user(user_id, request_obj):
    user = User.find_by_id(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')

    payload = require_json_body(request_obj)
    validated = validate_user_payload(payload, is_update=True)

    if 'email' in validated:
        existing_user = User.find_by_email(validated['email'])
        if existing_user is not None and existing_user.id != user_id:
            raise ConflictError('Email já cadastrado')
        user.email = validated['email']

    if 'name' in validated:
        user.name = validated['name']
    if 'password' in validated:
        user.set_password(validated['password'])
    if 'role' in validated:
        user.role = validated['role']
    if 'active' in validated:
        user.active = validated['active']

    db.session.commit()
    logger.info('User updated: id=%s', user.id)
    return jsonify(user.to_dict()), 200


def delete_user(user_id):
    user = User.find_by_id(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')

    db.session.delete(user)
    db.session.commit()
    logger.info('User deleted: id=%s', user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def list_user_tasks(user_id):
    user = User.find_by_id(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')

    now = utc_now()
    tasks = Task.list_by_user_id(user_id)
    result = [
        {**task.to_dict(), 'overdue': task.is_overdue(reference_time=now)}
        for task in tasks
    ]
    return jsonify(result), 200


def login(request_obj):
    payload = require_json_body(request_obj)
    email, password = validate_login_payload(payload)

    user = User.find_by_email(email)
    if user is None or not user.check_password(password):
        raise AuthenticationError('Credenciais inválidas')

    if not user.active:
        raise ForbiddenError('Usuário inativo')

    token = generate_auth_token(user)
    logger.info('User authenticated: id=%s', user.id)
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': token,
    }), 200
