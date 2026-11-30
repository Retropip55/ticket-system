from dataclasses import dataclass, field
from datetime import datetime

from backend.core.models import Ticket


@dataclass
class Notification:
    ticket_id: int
    recipient_id: int
    message: str
    created_at: datetime = field(default_factory=datetime.now)
    is_read: bool = False


class NotificationService:
    def __init__(self):
        self._notifications: list[Notification] = []

    def send_status_notice(self, ticket: Ticket) -> None:
        notification = Notification(
            ticket_id=ticket.id,
            recipient_id=ticket.author_id,
            message=f"Ticket #{ticket.id}: status changed to {ticket.status.value}"
        )

        self._notifications.append(notification)

    def send_assignment_notice(self, ticket: Ticket) -> None:
        if ticket.executor_id is None:
            raise ValueError("Executor is not assigned")

        notification = Notification(
            ticket_id=ticket.id,
            recipient_id=ticket.executor_id,
            message=f"You have been assigned ticket #{ticket.id}: {ticket.title}"
        )

        self._notifications.append(notification)

    def list_notifications(
        self, user_id: int
    ) -> list[Notification]:
        return [
            item for item in self._notifications
            if item.recipient_id == user_id
        ]

    def count_unread(self, user_id: int) -> int:
        return sum(
            1 for item in self.list_notifications(user_id)
            if not item.is_read
        )

    def mark_all_as_read(self, user_id: int) -> None:
        for item in self.list_notifications(user_id):
            item.is_read = True
