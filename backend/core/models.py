from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Status(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    WAITING = "waiting"
    COMPLETED = "completed"
    REJECTED = "rejected"


class Priority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class Role(str, Enum):
    USER = "user"
    SPECIALIST = "specialist"
    ADMIN = "admin"


@dataclass
class User:
    id: int
    username: str
    password_hash: str = field(repr=False)
    role: str = "user"

    def __post_init__(self):
        self.username = self.username.strip()

        if self.id < 1:
            raise ValueError("Invalid user ID")

        if not self.username:
            raise ValueError("Username is required")

        if not self.password_hash:
            raise ValueError("Password hash is required")

        if self.role not in [role.value for role in Role]:
            raise ValueError("Invalid user role")


@dataclass
class Ticket:
    id: int
    title: str
    description: str
    author_id: int
    priority: str = "normal"
    status: Status = Status.NEW
    executor_id: int | None = None
    comments: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        self.title = self.title.strip()
        self.description = self.description.strip()

        if self.id < 1:
            raise ValueError("Invalid ticket ID")

        if self.author_id < 1:
            raise ValueError("Invalid author ID")

        if not self.title:
            raise ValueError("Title is required")

        if not self.description:
            raise ValueError("Description is required")

        if self.priority not in [p.value for p in Priority]:
            raise ValueError("Invalid priority")

        self.status = Status(self.status)

        if self.executor_id is not None and self.executor_id < 1:
            raise ValueError("Invalid executor ID")

    def add_comment(self, text: str) -> None:
        text = text.strip()

        if not text:
            raise ValueError("Comment cannot be empty")

        self.comments.append(text)

    def change_status(self, status: Status) -> None:
        self.status = Status(status)

    def assign_executor(self, executor_id: int) -> None:
        if executor_id < 1:
            raise ValueError("Invalid executor ID")

        self.executor_id = executor_id

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "author_id": self.author_id,
            "priority": self.priority,
            "status": self.status.value,
            "executor_id": self.executor_id,
            "comments": list(self.comments),
            "created_at": self.created_at.isoformat()
        }
