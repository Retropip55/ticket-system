from backend.core.models import User


class AuthService:
    def register(self, username: str, password: str) -> User:
        raise NotImplementedError

    def login(self, username: str, password: str) -> User:
        raise NotImplementedError

    def logout(self) -> None:
        raise NotImplementedError

    def get_current_user(self) -> User | None:
        raise NotImplementedError

    def check_permission(self, user: User, role: str) -> bool:
        raise NotImplementedError
