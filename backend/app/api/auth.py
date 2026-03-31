import logging
from functools import wraps

from flask import Blueprint, jsonify, request, g
from pydantic import ValidationError

from app.database import get_db
from app.schemas.auth import LoginSchema
from app.services.auth_service import AuthService

logger = logging.getLogger(__name__)
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
_service = AuthService()


def _get_current_user(f):
    """Decorator: inject authenticated user into g.user or return 401."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid authorization header"}), 401
        token = auth_header.split(" ", 1)[1]
        db = next(get_db())
        user = _service.get_user_from_token(db, token)
        if not user:
            return jsonify({"error": "Invalid or expired token"}), 401
        g.user = user
        g.db = db
        return f(*args, **kwargs)
    return decorated


@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = LoginSchema.model_validate(request.get_json() or {})
        db = next(get_db())
        result = _service.login(db, data.email, data.password)
        return jsonify(result), 200
    except ValidationError as e:
        return jsonify({"errors": e.errors()}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 401
    except Exception as e:
        logger.error(f"Login error: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@auth_bp.route("/me", methods=["GET"])
@_get_current_user
def me():
    return jsonify({"user": g.user.to_dict()}), 200


@auth_bp.route("/logout", methods=["POST"])
@_get_current_user
def logout():
    logger.info(f"User logged out: {g.user.email}")
    return jsonify({"message": "Logged out successfully"}), 200
