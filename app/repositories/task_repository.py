from typing import Optional
from datetime import datetime, timezone
from ..extensions import db
from ..models.task import Task, TaskStatus, TaskPriority
from .base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self):
        super().__init__(Task)

    def get_by_org(self, org_id: int, page: int, per_page: int, search: str = None, status: str = None, assigned_to: int = None, priority: str = None):
        q = db.select(Task).where(Task.organization_id == org_id).order_by(Task.due_date.asc().nullslast(), Task.created_at.desc())
        if search:
            q = q.where(Task.title.ilike(f"%{search}%"))
        if status:
            try:
                q = q.where(Task.status == TaskStatus(status))
            except ValueError:
                pass
        if assigned_to:
            q = q.where(Task.assigned_to_id == assigned_to)
        if priority:
            try:
                q = q.where(Task.priority == TaskPriority(priority))
            except ValueError:
                pass
        return db.paginate(q, page=page, per_page=per_page, error_out=False)

    def get_by_org_and_id(self, org_id: int, task_id: int) -> Optional[Task]:
        return db.session.execute(
            db.select(Task).where(Task.organization_id == org_id, Task.id == task_id)
        ).scalar_one_or_none()

    def get_overdue(self, org_id: int):
        now = datetime.now(timezone.utc)
        return db.session.execute(
            db.select(Task).where(
                Task.organization_id == org_id,
                Task.due_date < now,
                Task.status.not_in([TaskStatus.COMPLETED, TaskStatus.CANCELLED])
            )
        ).scalars().all()

    def count_by_status(self, org_id: int) -> dict:
        rows = db.session.execute(
            db.select(Task.status, db.func.count(Task.id))
            .where(Task.organization_id == org_id)
            .group_by(Task.status)
        ).all()
        return {row[0].value: row[1] for row in rows}
