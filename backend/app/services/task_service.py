import logging
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.task import Task

logger = logging.getLogger(__name__)


class TaskService:

    def get_tasks(
        self,
        db: Session,
        user_id: int,
        status: Optional[str] = None,
        sort_by: str = "created_at",
    ) -> List[Task]:
        """Return all tasks for a user, optionally filtered by status."""
        query = db.query(Task).filter(Task.user_id == user_id)
        if status:
            query = query.filter(Task.status == status)
        if sort_by == "priority":
            query = query.order_by(Task.priority.desc())
        else:
            query = query.order_by(Task.created_at.desc())
        return query.all()

    def get_task(self, db: Session, task_id: int, user_id: int) -> Task:
        """Return a single task owned by user. Raises ValueError if not found."""
        task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")
        return task

    def create_task(self, db: Session, user_id: int, data: dict) -> Task:
        """Create a new task for the user."""
        task = Task(user_id=user_id, **data)
        db.add(task)
        db.commit()
        db.refresh(task)
        logger.info(f"Task created: id={task.id} user_id={user_id}")
        return task

    def update_task(self, db: Session, task_id: int, user_id: int, data: dict) -> Task:
        """Update allowed fields on a task. Raises ValueError if not found."""
        task = self.get_task(db, task_id, user_id)
        for field, value in data.items():
            if value is not None:
                setattr(task, field, value)
        task.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(task)
        logger.info(f"Task updated: id={task_id} user_id={user_id}")
        return task

    def delete_task(self, db: Session, task_id: int, user_id: int) -> None:
        """Delete a task. Raises ValueError if not found."""
        task = self.get_task(db, task_id, user_id)
        db.delete(task)
        db.commit()
        logger.info(f"Task deleted: id={task_id} user_id={user_id}")

    def archive_completed(self, db: Session, user_id: int) -> int:
        """Bulk-archive all completed tasks for the user. Returns count."""
        tasks = db.query(Task).filter(
            Task.user_id == user_id, Task.status == "completed"
        ).all()
        for task in tasks:
            task.status = "archived"
            task.updated_at = datetime.utcnow()
        db.commit()
        logger.info(f"Archived {len(tasks)} tasks for user_id={user_id}")
        return len(tasks)
