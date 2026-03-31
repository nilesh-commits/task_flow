import logging
import os
from flask import Flask
from flask_cors import CORS

from app.database import init_db
from app.api.auth import auth_bp
from app.api.tasks import tasks_bp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "taskflow-dev-secret")

    CORS(app, origins=os.environ.get("CORS_ORIGIN", "http://localhost:5173"))

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    with app.app_context():
        init_db()
        _seed_admin()

    logger.info("TaskFlow application initialized")
    return app


def _seed_admin():
    from app.database import SessionLocal
    from app.models.user import User
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@taskflow.com").first():
            admin = User(email="admin@taskflow.com", role="admin")
            admin.set_password("admin123")
            db.add(admin)
            db.commit()
            logger.info("Admin user created: admin@taskflow.com")
    finally:
        db.close()
