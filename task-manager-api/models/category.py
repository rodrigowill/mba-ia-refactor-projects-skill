"""Category domain model and data-access queries."""
from sqlalchemy import func

from config.constants import (
    DEFAULT_CATEGORY_COLOR,
    MAX_CATEGORY_DESCRIPTION_LENGTH,
    MAX_CATEGORY_NAME_LENGTH,
)
from database import UTCDateTime, db
from utils.helpers import format_timestamp, utc_now


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(MAX_CATEGORY_NAME_LENGTH), nullable=False)
    description = db.Column(db.String(MAX_CATEGORY_DESCRIPTION_LENGTH), nullable=True)
    color = db.Column(db.String(7), default=DEFAULT_CATEGORY_COLOR, nullable=False)
    created_at = db.Column(UTCDateTime, default=utc_now, nullable=False)

    tasks = db.relationship(
        'Task',
        back_populates='category',
        passive_deletes=True,
    )

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'created_at': format_timestamp(self.created_at),
        }

    @classmethod
    def find_by_id(cls, category_id):
        return db.session.get(cls, category_id)

    @classmethod
    def count_all(cls):
        return db.session.scalar(db.select(func.count(cls.id))) or 0

    @classmethod
    def list_with_task_counts(cls):
        from models.task import Task

        statement = (
            db.select(cls, func.count(Task.id).label('task_count'))
            .outerjoin(Task, Task.category_id == cls.id)
            .group_by(cls.id)
            .order_by(cls.id.asc())
        )
        return db.session.execute(statement).all()
