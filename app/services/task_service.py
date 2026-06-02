from datetime import datetime, timezone
from ..models.task import Task, TaskStatus
from ..repositories.task_repository import TaskRepository
from ..repositories.activity_repository import ActivityRepository
from ..extensions import db


class TaskService:
    def __init__(self):
        self.task_repo = TaskRepository()
        self.activity_repo = ActivityRepository()

    def create(self, org_id: int, user_id: int, **kwargs) -> Task:
        task = Task(organization_id=org_id, **kwargs)
        self.task_repo.save(task)
        self.activity_repo.log(org_id, user_id, "created", "task", task.id,
                               f"Task '{task.title}' created")
        return task

    def update(self, task: Task, user_id: int, **kwargs) -> Task:
        for key, value in kwargs.items():
            if hasattr(task, key):
                setattr(task, key, value)
        if task.status == TaskStatus.COMPLETED and not task.completed_at:
            task.completed_at = datetime.now(timezone.utc)
        db.session.commit()
        self.activity_repo.log(task.organization_id, user_id, "updated", "task", task.id,
                               f"Task '{task.title}' updated to {task.status.value}")
        return task

    def delete(self, task: Task, user_id: int):
        self.task_repo.delete(task)

    def get_paginated(self, org_id: int, page: int, per_page: int, **filters):
        return self.task_repo.get_by_org(org_id, page, per_page, **filters)

    def get_by_id(self, org_id: int, task_id: int):
        return self.task_repo.get_by_org_and_id(org_id, task_id)

    def get_status_counts(self, org_id: int):
        return self.task_repo.count_by_status(org_id)

    def get_overdue(self, org_id: int):
        return self.task_repo.get_overdue(org_id)
