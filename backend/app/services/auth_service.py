import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from sqlalchemy.orm import Session

from app.models.user import User

logger = logging.getLogger(__name__)

JWT_SECRET = os.environ.get("JWT_SECRET", "taskflow-secret-key-change-in-prod")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24


class AuthService:

    def login(self, db: Session, email: str, password: str) -> dict:
        """Validate credentials and return JWT token + user info."""
        user = db.query(User).filter(User.email == email.lower()).first()
        if not user or not user.check_password(password):
            logger.warning(f"Failed login attempt for email: {email}")
            raise ValueError("Invalid email or password")
        token = self._create_token(user.id, user.email, user.role)
        logger.info(f"User logged in: {user.email} (id={user.id})")
        return {"token": token, "user": user.to_dict()}

    def get_user_from_token(self, db: Session, token: str) -> Optional[User]:
        """Decode JWT and return the corresponding User."""
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            user_id: int = payload.get("sub")
            if user_id is None:
                return None
            return db.query(User).filter(User.id == user_id).first()
        except jwt.ExpiredSignatureError:
            logger.warning("Expired JWT token received")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid JWT token: {e}")
            return None

    def _create_token(self, user_id: int, email: str, role: str) -> str:
        payload = {
            "sub": user_id,
            "email": email,
            "role": role,
            "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRY_HOURS),
        }
        return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
