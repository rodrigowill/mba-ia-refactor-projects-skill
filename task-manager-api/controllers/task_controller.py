"""Task domain controller."""
import logging
from flask import jsonify

from config.constants import MAX_PRIORITY, MIN_PRIORITY
from database import db
from middlewares.error_handler import NotFoundError, ValidationError
from models.category import Category
from models.task import Task
from models.user import User
from utils.helpers import calculate_percentage, utc_now
from utils.validators import (
    require_json_body,
    validate_positive_int_param,
    validate_task_payload,
)

logger = logging.getLogger(__name__)


def _ensure_foreign_references_exist(user_id=None, category_id=None):
    if user_id is not None and User.find_by_id(user_id) is None:
        raise NotFoundError('Usuário não encontrado')
    if category_id is not None and Category.find_by_id(category_id) is None:
        raise NotFoundError('Categoria não encontrada')


def list_tasks():
    now = utc_now()
    tasks = Task.list_all_with_relations()
    result = [
        {
            **task.to_dict(),
            'overdue': task.is_overdue(reference_time=now),
            'user_name': task.user.name if task.user else None,
            'category_name': task.category.name if task.category else None,
        }
        for task in tasks
    ]
    return jsonify(result), 200


def get_task(task_id):
    task = Task.find_by_id(task_id)
    if task is None:
        raise NotFoundError('Task não encontrada')

    response = task.to_dict()
    response['overdue'] = task.is_overdue()
    return jsonify(response), 200


def create_task(request_obj):
    payload = require_json_body(request_obj)
    validated = validate_task_payload(payload, is_update=False)

    _ensure_foreign_references_exist(
        user_id=validated.get('user_id'),
        category_id=validated.get('category_id'),
    )

    task = Task(**validated)
    db.session.add(task)
    db.session.commit()
    logger.info('Task created: id=%s title=%s', task.id, task.title)
    return jsonify(task.to_dict()), 201


def update_task(task_id, request_obj):
    task = Task.find_by_id(task_id)
    if task is None:
        raise NotFoundError('Task não encontrada')

    payload = require_json_body(request_obj)
    validated = validate_task_payload(payload, is_update=True)

    _ensure_foreign_references_exist(
        user_id=validated.get('user_id'),
        category_id=validated.get('category_id'),
    )

    for field_name, field_value in validated.items():
        setattr(task, field_name, field_value)

    task.updated_at = utc_now()
    db.session.commit()
    logger.info('Task updated: id=%s', task.id)
    return jsonify(task.to_dict()), 200


def delete_task(task_id):
    task = Task.find_by_id(task_id)
    if task is None:
        raise NotFoundError('Task não encontrada')

    db.session.delete(task)
    db.session.commit()
    logger.info('Task deleted: id=%s', task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks(args):
    query_text = args.get('q', '').strip()
    status = args.get('status', '').strip()
    priority = validate_positive_int_param(args.get('priority'), 'priority')
    user_id = validate_positive_int_param(args.get('user_id'), 'user_id')

    if priority is not None and not (MIN_PRIORITY <= priority <= MAX_PRIORITY):
        raise ValidationError(
            f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}'
        )

    tasks = Task.search(
        query_text=query_text,
        status=status,
        priority=priority,
        user_id=user_id,
    )
    return jsonify([task.to_dict() for task in tasks]), 200


def get_task_stats():
    stats_row = Task.get_status_and_overdue_stats()
    total = int(stats_row.total)
    done = int(stats_row.done)

    response = {
        'total': total,
        'pending': int(stats_row.pending),
        'in_progress': int(stats_row.in_progress),
        'done': done,
        'cancelled': int(stats_row.cancelled),
        'overdue': int(stats_row.overdue),
        'completion_rate': calculate_percentage(done, total),
    }
    return jsonify(response), 200
