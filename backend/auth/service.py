from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from backend.core.models import User, Role
from backend.data_access.repositories import UserRepository


class AuthService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
        self._current_user: User | None = None

    def register(self, username: str, password: str) -> User:
        username = username.strip()

        if len(username) < 3:
            raise ValueError("Username must contain at least 3 characters")

        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters")

        if self.repository.get_user(username) is not None:
            raise ValueError("Username already exists")

        user = User(
            id=self.repository.next_id(),
            username=username,
            password_hash=generate_password_hash(password),
            role=Role.USER.value
        )

        return self.repository.add_user(user)

    def login(self, username: str, password: str) -> User:
        user = self.repository.get_user(username.strip())

        if user is None:
            raise PermissionError("Invalid username or password")

        if not check_password_hash(user.password_hash, password):
            raise PermissionError("Invalid username or password")

        self._current_user = user
        return user

    def logout(self) -> None:
        self._current_user = None

    def get_current_user(self) -> User | None:
        return self._current_user

    def check_permission(self, user: User, role: str) -> bool:
        if role not in [item.value for item in Role]:
            raise ValueError("Invalid role")

        permissions = {
            "user": 1,
            "specialist": 2,
            "admin": 3
        }

        return permissions[user.role] >= permissions[role]
