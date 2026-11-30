from datetime import datetime

from backend.core.models import Ticket
from backend.notifications.service import Notification
from backend.data_access.database import (
    DATABASE_PATH,
    get_connection,
    init_database
)


STATUS_NAMES = {
    "new": "Новая",
    "in_progress": "В работе",
    "waiting": "Ожидает",
    "completed": "Выполнена",
    "rejected": "Отклонена"
}


class SQLiteNotificationService:

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        init_database(self.db_path)

    def _save(self, notification: Notification):
        with get_connection(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO notifications (
                    ticket_id,
                    recipient_id,
                    message,
                    created_at,
                    is_read
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    notification.ticket_id,
                    notification.recipient_id,
                    notification.message,
                    notification.created_at.isoformat(),
                    int(notification.is_read)
                )
            )

    def send_status_notice(self, ticket: Ticket) -> None:
        status = STATUS_NAMES.get(
            ticket.status.value,
            ticket.status.value
        )

        notification = Notification(
            ticket_id=ticket.id,
            recipient_id=ticket.author_id,
            message=(
                f"Статус заявки №{ticket.id} "
                f"изменён на «{status}»."
            )
        )

        self._save(notification)

    def send_assignment_notice(self, ticket: Ticket) -> None:
        if ticket.executor_id is None:
            raise ValueError("Executor is not assigned")

        notification = Notification(
            ticket_id=ticket.id,
            recipient_id=ticket.executor_id,
            message=(
                f"Вам назначена заявка №{ticket.id}: "
                f"{ticket.title}"
            )
        )

        self._save(notification)

    def list_notifications(
        self, user_id: int
    ) -> list[Notification]:

        with get_connection(self.db_path) as connection:
            rows = connection.execute(
                """
                SELECT * FROM notifications
                WHERE recipient_id = ?
                ORDER BY id
                """,
                (user_id,)
            ).fetchall()

            return [
                Notification(
                    ticket_id=row["ticket_id"],
                    recipient_id=row["recipient_id"],
                    message=row["message"],
                    created_at=datetime.fromisoformat(
                        row["created_at"]
                    ),
                    is_read=bool(row["is_read"])
                )
                for row in rows
            ]

    def count_unread(self, user_id: int) -> int:
        with get_connection(self.db_path) as connection:
            return connection.execute(
                """
                SELECT COUNT(*)
                FROM notifications
                WHERE recipient_id = ?
                AND is_read = 0
                """,
                (user_id,)
            ).fetchone()[0]

    def mark_all_as_read(self, user_id: int) -> None:
        with get_connection(self.db_path) as connection:
            connection.execute(
                """
                UPDATE notifications
                SET is_read = 1
                WHERE recipient_id = ?
                """,
                (user_id,)
            )
