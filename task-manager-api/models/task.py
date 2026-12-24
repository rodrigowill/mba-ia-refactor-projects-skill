"""Task domain model, overdue logic, and SQLAlchemy 2.0 queries."""
from sqlalchemy import and_, case, func, or_, update
from sqlalchemy.orm import joinedload

from config.constants import (
    CLOSED_TASK_STATUSES,
    DEFAULT_PRIORITY,
    DEFAULT_TASK_STATUS,
    HIGH_PRIORITY_THRESHOLD,
    MAX_TITLE_LENGTH,
    TASK_STATUS_CANCELLED,
    TASK_STATUS_DONE,
    TASK_STATUS_IN_PROGRESS,
    TASK_STATUS_PENDING,
)
from database import UTCDateTime, db
from utils.helpers import format_timestamp, normalize_utc, utc_now


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(MAX_TITLE_LENGTH), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=DEFAULT_TASK_STATUS, nullable=False)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY, nullable=False)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='CASCADE'),
        nullable=True,
    )
    category_id = db.Column(
        db.Integer,
        db.ForeignKey('categories.id', ondelete='SET NULL'),
        nullable=True,
    )
    created_at = db.Column(UTCDateTime, default=utc_now, nullable=False)
    updated_at = db.Column(UTCDateTime, default=utc_now, onupdate=utc_now, nullable=False)
    due_date = db.Column(UTCDateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', back_populates='tasks')
    category = db.relationship('Category', back_populates='tasks')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': format_timestamp(self.created_at),
            'updated_at': format_timestamp(self.updated_at),
            'due_date': format_timestamp(self.due_date),
            'tags': self.tags.split(',') if self.tags else [],
        }

    def is_overdue(self, reference_time=None):
        if self.due_date is None or self.status in CLOSED_TASK_STATUSES:
            return False
        now = normalize_utc(reference_time) if reference_time else utc_now()
        return normalize_utc(self.due_date) < now

    @classmethod
    def find_by_id(cls, task_id):
        return db.session.get(cls, task_id)

    @classmethod
    def list_all_with_relations(cls):
        statement = (
            db.select(cls)
            .options(joinedload(cls.user), joinedload(cls.category))
            .order_by(cls.id.asc())
        )
        return db.session.scalars(statement).all()

    @classmethod
    def list_by_user_id(cls, user_id):
        statement = (
            db.select(cls)
            .where(cls.user_id == user_id)
            .order_by(cls.id.asc())
        )
        return db.session.scalars(statement).all()

    @classmethod
    def search(cls, query_text='', status='', priority=None, user_id=None):
        statement = db.select(cls)
        if query_text:
            like_pattern = f'%{query_text}%'
            statement = statement.where(
                or_(
                    cls.title.like(like_pattern),
                    cls.description.like(like_pattern),
                )
            )
        if status:
            statement = statement.where(cls.status == status)
        if priority is not None:
            statement = statement.where(cls.priority == priority)
        if user_id is not None:
            statement = statement.where(cls.user_id == user_id)
        return db.session.scalars(statement.order_by(cls.id.asc())).all()

    @classmethod
    def detach_category(cls, category_id):
        statement = (
            update(cls)
            .where(cls.category_id == category_id)
            .values(category_id=None)
        )
        db.session.execute(statement)

    @classmethod
    def _overdue_condition(cls, reference_time):
        return and_(
            cls.due_date.is_not(None),
            cls.due_date < reference_time,
            cls.status.not_in(CLOSED_TASK_STATUSES),
        )

    @classmethod
    def get_status_and_overdue_stats(cls, reference_time=None):
        now = reference_time or utc_now()
        overdue_cond = cls._overdue_condition(now)
        statement = db.select(
            func.count(cls.id).label('total'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_PENDING, 1), else_=0)), 0).label('pending'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_IN_PROGRESS, 1), else_=0)), 0).label('in_progress'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_DONE, 1), else_=0)), 0).label('done'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_CANCELLED, 1), else_=0)), 0).label('cancelled'),
            func.coalesce(func.sum(case((overdue_cond, 1), else_=0)), 0).label('overdue'),
        )
        return db.session.execute(statement).one()

    @classmethod
    def get_summary_aggregates(cls, reference_time=None, recent_cutoff=None):
        now = reference_time or utc_now()
        cutoff = recent_cutoff or now
        statement = db.select(
            func.count(cls.id).label('total_tasks'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_PENDING, 1), else_=0)), 0).label('pending'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_IN_PROGRESS, 1), else_=0)), 0).label('in_progress'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_DONE, 1), else_=0)), 0).label('done'),
            func.coalesce(func.sum(case((cls.status == TASK_STATUS_CANCELLED, 1), else_=0)), 0).label('cancelled'),
            func.coalesce(func.sum(case((cls.priority == 1, 1), else_=0)), 0).label('priority_1'),
            func.coalesce(func.sum(case((cls.priority == 2, 1), else_=0)), 0).label('priority_2'),
            func.coalesce(func.sum(case((cls.priority == 3, 1), else_=0)), 0).label('priority_3'),
            func.coalesce(func.sum(case((cls.priority == 4, 1), else_=0)), 0).label('priority_4'),
            func.coalesce(func.sum(case((cls.priority == 5, 1), else_=0)), 0).label('priority_5'),
            func.coalesce(func.sum(case((cls.created_at >= cutoff, 1), else_=0)), 0).label('recent_created'),
            func.coalesce(
                func.sum(
                    case(
                        (and_(cls.status == TASK_STATUS_DONE, cls.updated_at >= cutoff), 1),
                        else_=0,
                    )
                ),
                0,
            ).label('recent_done'),
        )
        return db.session.execute(statement).one()

    @classmethod
    def list_overdue(cls, reference_time=None):
        now = reference_time or utc_now()
        statement = (
            db.select(cls)
            .where(cls._overdue_condition(now))
            .order_by(cls.due_date.asc())
        )
        return db.session.scalars(statement).all()

    @classmethod
    def get_user_stats(cls, user_id, reference_time=None):
        now = reference_time or utc_now()
        overdue_cond = cls._overdue_condition(now)
        statement = (
            db.select(
                func.count(cls.id).label('total'),
                func.coalesce(func.sum(case((cls.status == TASK_STATUS_DONE, 1), else_=0)), 0).label('done'),
                func.coalesce(func.sum(case((cls.status == TASK_STATUS_PENDING, 1), else_=0)), 0).label('pending'),
                func.coalesce(func.sum(case((cls.status == TASK_STATUS_IN_PROGRESS, 1), else_=0)), 0).label('in_progress'),
                func.coalesce(func.sum(case((cls.status == TASK_STATUS_CANCELLED, 1), else_=0)), 0).label('cancelled'),
                func.coalesce(func.sum(case((overdue_cond, 1), else_=0)), 0).label('overdue'),
                func.coalesce(func.sum(case((cls.priority <= HIGH_PRIORITY_THRESHOLD, 1), else_=0)), 0).label('high_priority'),
            )
            .where(cls.user_id == user_id)
        )
        return db.session.execute(statement).one()
