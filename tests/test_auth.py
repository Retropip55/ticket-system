import pytest

from werkzeug.security import check_password_hash
from backend.core.models import User
from backend.auth.service import AuthService
from backend.data_access.repositories import UserRepository


@pytest.fixture
def auth():
    return AuthService(UserRepository())


def test_register(auth):
    user = auth.register("alex", "Test123456")
    assert user.username == "alex"
    assert user.role == "user"


def test_password_hash(auth):
    user = auth.register("alex", "Test123456")
    assert user.password_hash != "Test123456"
    assert check_password_hash(
        user.password_hash, "Test123456"
    )


def test_short_username(auth):
    with pytest.raises(ValueError):
        auth.register("ab", "Test123456")


def test_short_password(auth):
    with pytest.raises(ValueError):
        auth.register("alex", "123")


def test_duplicate_registration(auth):
    auth.register("alex", "Test123456")

    with pytest.raises(ValueError):
        auth.register("alex", "Test123456")


def test_login(auth):
    auth.register("alex", "Test123456")
    user = auth.login("alex", "Test123456")
    assert user.username == "alex"


def test_wrong_password(auth):
    auth.register("alex", "Test123456")

    with pytest.raises(PermissionError):
        auth.login("alex", "WrongPassword")


def test_unknown_user(auth):
    with pytest.raises(PermissionError):
        auth.login("unknown", "Test123456")


def test_current_user(auth):
    auth.register("alex", "Test123456")
    auth.login("alex", "Test123456")
    assert auth.get_current_user().username == "alex"


def test_logout(auth):
    auth.register("alex", "Test123456")
    auth.login("alex", "Test123456")
    auth.logout()
    assert auth.get_current_user() is None


def test_user_permission(auth):
    user = User(1, "alex", "demo_hash", "user")
    assert auth.check_permission(user, "user")
    assert not auth.check_permission(user, "admin")


def test_specialist_permission(auth):
    user = User(1, "max", "demo_hash", "specialist")
    assert auth.check_permission(user, "user")
    assert auth.check_permission(user, "specialist")
    assert not auth.check_permission(user, "admin")


def test_admin_permission(auth):
    user = User(1, "admin", "demo_hash", "admin")
    assert auth.check_permission(user, "user")
    assert auth.check_permission(user, "specialist")
    assert auth.check_permission(user, "admin")


def test_invalid_permission_role(auth):
    user = User(1, "alex", "demo_hash")

    with pytest.raises(ValueError):
        auth.check_permission(user, "unknown")
