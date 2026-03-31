import pytest
from app.services.auth_service import AuthService
from app.models.user import User


@pytest.fixture
def service():
    return AuthService()


def test_login_valid_credentials(db, test_user, service):
    result = service.login(db, "test@example.com", "password123")
    assert "token" in result
    assert result["user"]["email"] == "test@example.com"


def test_login_wrong_password(db, service):
    with pytest.raises(ValueError, match="Invalid email or password"):
        service.login(db, "test@example.com", "wrongpassword")


def test_login_unknown_email(db, service):
    with pytest.raises(ValueError, match="Invalid email or password"):
        service.login(db, "nobody@example.com", "any")


def test_get_user_from_valid_token(db, test_user, service):
    result = service.login(db, "test@example.com", "password123")
    user = service.get_user_from_token(db, result["token"])
    assert user is not None
    assert user.id == test_user.id


def test_get_user_from_invalid_token(db, service):
    user = service.get_user_from_token(db, "invalid.token.here")
    assert user is None


def test_get_user_from_empty_token(db, service):
    user = service.get_user_from_token(db, "")
    assert user is None
