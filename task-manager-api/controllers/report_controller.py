"""Reporting and analytics controller."""
from datetime import timedelta
from flask import jsonify

from config.constants import PRIORITY_LABELS, RECENT_ACTIVITY_DAYS
from middlewares.error_handler import NotFoundError
from models.category import Category
from models.task import Task
from models.user import User
from utils.helpers import (
    calculate_percentage,
    format_timestamp,
    normalize_utc,
    utc_now,
)


def get_summary_report():
    now = utc_now()
    recent_cutoff = now - timedelta(days=RECENT_ACTIVITY_DAYS)

    aggregates = Task.get_summary_aggregates(
        reference_time=now,
        recent_cutoff=recent_cutoff,
    )
    total_users = User.count_all()
    total_categories = Category.count_all()
    overdue_tasks = Task.list_overdue(reference_time=now)
    productivity_rows = User.list_productivity_stats()

    overdue_items = [
        {
            'id': task.id,
            'title': task.title,
            'due_date': format_timestamp(task.due_date),
            'days_overdue': (now - normalize_utc(task.due_date)).days,
        }
        for task in overdue_tasks
    ]

    user_productivity = [
        {
            'user_id': row.user_id,
            'user_name': row.user_name,
            'total_tasks': int(row.total_tasks),
            'completed_tasks': int(row.completed_tasks),
            'completion_rate': calculate_percentage(
                int(row.completed_tasks),
                int(row.total_tasks),
            ),
        }
        for row in productivity_rows
    ]

    report = {
        'generated_at': format_timestamp(now),
        'overview': {
            'total_tasks': int(aggregates.total_tasks),
            'total_users': int(total_users),
            'total_categories': int(total_categories),
        },
        'tasks_by_status': {
            'pending': int(aggregates.pending),
            'in_progress': int(aggregates.in_progress),
            'done': int(aggregates.done),
            'cancelled': int(aggregates.cancelled),
        },
        'tasks_by_priority': {
            PRIORITY_LABELS[1]: int(aggregates.priority_1),
            PRIORITY_LABELS[2]: int(aggregates.priority_2),
            PRIORITY_LABELS[3]: int(aggregates.priority_3),
            PRIORITY_LABELS[4]: int(aggregates.priority_4),
            PRIORITY_LABELS[5]: int(aggregates.priority_5),
        },
        'overdue': {
            'count': len(overdue_items),
            'tasks': overdue_items,
        },
        'recent_activity': {
            'tasks_created_last_7_days': int(aggregates.recent_created),
            'tasks_completed_last_7_days': int(aggregates.recent_done),
        },
        'user_productivity': user_productivity,
    }
    return jsonify(report), 200


def get_user_report(user_id):
    user = User.find_by_id(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')

    stats_row = Task.get_user_stats(user_id=user_id)
    total = int(stats_row.total)
    done = int(stats_row.done)

    report = {
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
        'statistics': {
            'total_tasks': total,
            'done': done,
            'pending': int(stats_row.pending),
            'in_progress': int(stats_row.in_progress),
            'cancelled': int(stats_row.cancelled),
            'overdue': int(stats_row.overdue),
            'high_priority': int(stats_row.high_priority),
            'completion_rate': calculate_percentage(done, total),
        },
    }
    return jsonify(report), 200
