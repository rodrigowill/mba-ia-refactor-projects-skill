"""Category domain controller."""
import logging
from flask import jsonify

from database import db
from middlewares.error_handler import NotFoundError
from models.category import Category
from models.task import Task
from utils.validators import require_json_body, validate_category_payload

logger = logging.getLogger(__name__)


def list_categories():
    rows = Category.list_with_task_counts()
    result = [
        {**category.to_dict(), 'task_count': task_count}
        for category, task_count in rows
    ]
    return jsonify(result), 200


def create_category(request_obj):
    payload = require_json_body(request_obj)
    validated = validate_category_payload(payload, is_update=False)

    category = Category(**validated)
    db.session.add(category)
    db.session.commit()
    logger.info('Category created: id=%s name=%s', category.id, category.name)
    return jsonify(category.to_dict()), 201


def update_category(category_id, request_obj):
    category = Category.find_by_id(category_id)
    if category is None:
        raise NotFoundError('Categoria não encontrada')

    payload = require_json_body(request_obj)
    validated = validate_category_payload(payload, is_update=True)

    for field_name, field_value in validated.items():
        setattr(category, field_name, field_value)

    db.session.commit()
    logger.info('Category updated: id=%s', category.id)
    return jsonify(category.to_dict()), 200


def delete_category(category_id):
    category = Category.find_by_id(category_id)
    if category is None:
        raise NotFoundError('Categoria não encontrada')

    Task.detach_category(category_id)
    db.session.delete(category)
    db.session.commit()
    logger.info('Category deleted: id=%s', category_id)
    return jsonify({'message': 'Categoria deletada'}), 200
