import pytest
from app.services.task_service import TaskService
from app.models.user import User


@pytest.fixture
def service():
    return TaskService()


@pytest.fixture
def other_user(db):
    user = User(email="other@example.com", role="user")
    user.set_password("pass123")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_create_task_success(db, test_user, service):
    task = service.create_task(db, test_user.id, {"title": "Test Task", "priority": 2})
    assert task.id is not None
    assert task.title == "Test Task"
    assert task.status == "pending"
    assert task.user_id == test_user.id


def test_get_tasks_returns_only_user_tasks(db, test_user, other_user, service):
    service.create_task(db, test_user.id, {"title": "My Task", "priority": 1})
    service.create_task(db, other_user.id, {"title": "Other Task", "priority": 1})
    tasks = service.get_tasks(db, test_user.id)
    assert len(tasks) == 1
    assert tasks[0].title == "My Task"


def test_get_tasks_filter_by_status(db, test_user, service):
    service.create_task(db, test_user.id, {"title": "Task A", "priority": 1})
    task_b = service.create_task(db, test_user.id, {"title": "Task B", "priority": 1})
    service.update_task(db, task_b.id, test_user.id, {"status": "completed"})
    pending = service.get_tasks(db, test_user.id, status="pending")
    assert len(pending) == 1


def test_update_task_success(db, test_user, service):
    task = service.create_task(db, test_user.id, {"title": "Original", "priority": 1})
    updated = service.update_task(db, task.id, test_user.id, {"title": "Updated", "status": "in_progress"})
    assert updated.title == "Updated"
    assert updated.status == "in_progress"


def test_update_task_not_found(db, test_user, service):
    with pytest.raises(ValueError, match="Task 9999 not found"):
        service.update_task(db, 9999, test_user.id, {"title": "X"})


def test_delete_task_success(db, test_user, service):
    task = service.create_task(db, test_user.id, {"title": "To Delete", "priority": 1})
    service.delete_task(db, task.id, test_user.id)
    tasks = service.get_tasks(db, test_user.id)
    assert len(tasks) == 0


def test_delete_task_not_found(db, test_user, service):
    with pytest.raises(ValueError):
        service.delete_task(db, 9999, test_user.id)


def test_data_isolation_get_task(db, test_user, other_user, service):
    task = service.create_task(db, other_user.id, {"title": "Private Task", "priority": 1})
    with pytest.raises(ValueError):
        service.get_task(db, task.id, test_user.id)


def test_archive_completed(db, test_user, service):
    t1 = service.create_task(db, test_user.id, {"title": "T1", "priority": 1})
    t2 = service.create_task(db, test_user.id, {"title": "T2", "priority": 1})
    service.update_task(db, t1.id, test_user.id, {"status": "completed"})
    service.update_task(db, t2.id, test_user.id, {"status": "completed"})
    count = service.archive_completed(db, test_user.id)
    assert count == 2
    tasks = service.get_tasks(db, test_user.id, status="archived")
    assert len(tasks) == 2
