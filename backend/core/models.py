from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Status(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    WAITING = "waiting"
    COMPLETED = "completed"
    REJECTED = "rejected"


@dataclass
class User:
    id: int
    username: str
    password_hash: str
    role: str = "user"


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
