import logging
import sqlite3
from functools import wraps

from flask import Blueprint, jsonify, request, g
from pydantic import ValidationError

from app.database import get_db
from app.schemas.task import TaskCreateSchema, TaskUpdateSchema
from app.services.auth_service import AuthService
from app.services.task_service import TaskService

logger = logging.getLogger(__name__)
tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")
_auth = AuthService()
_service = TaskService()


def _require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "Unauthorized"}), 401
        db = next(get_db())
        user = _auth.get_user_from_token(db, header.split(" ", 1)[1])
        if not user:
            return jsonify({"error": "Invalid or expired token"}), 401
        g.user = user
        g.db = db
        return f(*args, **kwargs)
    return decorated


@tasks_bp.route("", methods=["GET"])
@_require_auth
def list_tasks():
    status = request.args.get("status")
    sort_by = request.args.get("sort_by", "created_at")
    tasks = _service.get_tasks(g.db, g.user.id, status=status, sort_by=sort_by)
    return jsonify([t.to_dict() for t in tasks]), 200


@tasks_bp.route("", methods=["POST"])
@_require_auth
def create_task():
    try:
        data = TaskCreateSchema.model_validate(request.get_json() or {})
        task = _service.create_task(g.db, g.user.id, data.model_dump())
        return jsonify(task.to_dict()), 201
    except ValidationError as e:
        return jsonify({"errors": e.errors()}), 400
    except sqlite3.IntegrityError as e:
        logger.error(f"DB error: {e}")
        return jsonify({"error": "Database constraint violation"}), 409
    except Exception as e:
        logger.error(f"Unexpected: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@tasks_bp.route("/<int:task_id>", methods=["GET"])
@_require_auth
def get_task(task_id: int):
    try:
        task = _service.get_task(g.db, task_id, g.user.id)
        return jsonify(task.to_dict()), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@tasks_bp.route("/<int:task_id>", methods=["PUT"])
@_require_auth
def update_task(task_id: int):
    try:
        data = TaskUpdateSchema.model_validate(request.get_json() or {})
        task = _service.update_task(g.db, task_id, g.user.id, data.model_dump(exclude_none=True))
        return jsonify(task.to_dict()), 200
    except ValidationError as e:
        return jsonify({"errors": e.errors()}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        logger.error(f"Unexpected: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@_require_auth
def delete_task(task_id: int):
    try:
        _service.delete_task(g.db, task_id, g.user.id)
        return jsonify({"message": "Task deleted"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        logger.error(f"Unexpected: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@tasks_bp.route("/archive/completed", methods=["POST"])
@_require_auth
def archive_completed():
    count = _service.archive_completed(g.db, g.user.id)
    return jsonify({"archived": count}), 200
