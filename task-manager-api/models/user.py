"""User domain model and data-access queries."""
from sqlalchemy import case, func
from sqlalchemy.orm import selectinload
from werkzeug.security import check_password_hash, generate_password_hash

from config.constants import (
    DEFAULT_USER_ROLE,
    MAX_USER_EMAIL_LENGTH,
    MAX_USER_NAME_LENGTH,
    PASSWORD_HASH_METHOD,
    TASK_STATUS_DONE,
)
from database import UTCDateTime, db
from utils.helpers import format_timestamp, utc_now


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(MAX_USER_NAME_LENGTH), nullable=False)
    email = db.Column(db.String(MAX_USER_EMAIL_LENGTH), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=DEFAULT_USER_ROLE, nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(UTCDateTime, default=utc_now, nullable=False)

    tasks = db.relationship(
        'Task',
        back_populates='user',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': format_timestamp(self.created_at),
        }

    def set_password(self, plain_password):
        self.password = generate_password_hash(
            plain_password,
            method=PASSWORD_HASH_METHOD,
        )

    def check_password(self, plain_password):
        return check_password_hash(self.password, plain_password)

    @classmethod
    def find_by_id(cls, user_id):
        return db.session.get(cls, user_id)

    @classmethod
    def find_by_id_with_tasks(cls, user_id):
        statement = (
            db.select(cls)
            .options(selectinload(cls.tasks))
            .where(cls.id == user_id)
        )
        return db.session.scalar(statement)

    @classmethod
    def find_by_email(cls, email):
        statement = db.select(cls).where(cls.email == email)
        return db.session.scalar(statement)

    @classmethod
    def count_all(cls):
        return db.session.scalar(db.select(func.count(cls.id))) or 0

    @classmethod
    def list_with_task_counts(cls):
        from models.task import Task

        statement = (
            db.select(cls, func.count(Task.id).label('task_count'))
            .outerjoin(Task, Task.user_id == cls.id)
            .group_by(cls.id)
            .order_by(cls.id.asc())
        )
        return db.session.execute(statement).all()

    @classmethod
    def list_productivity_stats(cls):
        from models.task import Task

        completed_case = case((Task.status == TASK_STATUS_DONE, 1), else_=0)
        statement = (
            db.select(
                cls.id.label('user_id'),
                cls.name.label('user_name'),
                func.count(Task.id).label('total_tasks'),
                func.coalesce(func.sum(completed_case), 0).label('completed_tasks'),
            )
            .outerjoin(Task, Task.user_id == cls.id)
            .group_by(cls.id, cls.name)
            .order_by(cls.id.asc())
        )
        return db.session.execute(statement).all()
