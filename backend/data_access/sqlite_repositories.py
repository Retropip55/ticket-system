import sqlite3
from datetime import datetime

from backend.core.models import User, Ticket, Status
from backend.data_access.database import (
    DATABASE_PATH,
    get_connection,
    init_database
)


class SQLiteUserRepository:

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        init_database(self.db_path)

    @staticmethod
    def _to_user(row):
        if row is None:
            return None

        return User(
            id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
            role=row["role"]
        )

    def add_user(self, user: User) -> User:
        try:
            with get_connection(self.db_path) as connection:
                connection.execute(
                    """
                    INSERT INTO users
                    (id, username, password_hash, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        user.id,
                        user.username,
                        user.password_hash,
                        user.role
                    )
                )

        except sqlite3.IntegrityError as error:
            raise ValueError("User already exists or invalid data") from error

        return user

    def get_user(self, username: str):
        with get_connection(self.db_path) as connection:
            row = connection.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            ).fetchone()

            return self._to_user(row)

    def get_user_by_id(self, user_id: int):
        with get_connection(self.db_path) as connection:
            row = connection.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()

            return self._to_user(row)

    def list_users(self):
        with get_connection(self.db_path) as connection:
            rows = connection.execute(
                "SELECT * FROM users ORDER BY id"
            ).fetchall()

            return [self._to_user(row) for row in rows]

    def next_id(self) -> int:
        with get_connection(self.db_path) as connection:
            return connection.execute(
                "SELECT COALESCE(MAX(id), 0) + 1 FROM users"
            ).fetchone()[0]

    def update_user(self, user: User) -> User:
        with get_connection(self.db_path) as connection:
            cursor = connection.execute(
                """
                UPDATE users
                SET username = ?,
                    password_hash = ?,
                    role = ?
                WHERE id = ?
                """,
                (
                    user.username,
                    user.password_hash,
                    user.role,
                    user.id
                )
            )

            if cursor.rowcount == 0:
                raise LookupError("User not found")

        return user


class SQLiteTicketRepository:

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        init_database(self.db_path)

    @staticmethod
    def _to_ticket(connection, row):
        if row is None:
            return None

        comments = connection.execute(
            """
            SELECT content FROM comments
            WHERE ticket_id = ?
            ORDER BY id
            """,
            (row["id"],)
        ).fetchall()

        return Ticket(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            author_id=row["author_id"],
            priority=row["priority"],
            status=Status(row["status"]),
            executor_id=row["executor_id"],
            comments=[comment["content"] for comment in comments],
            created_at=datetime.fromisoformat(row["created_at"])
        )

    def add_ticket(self, ticket: Ticket) -> Ticket:
        try:
            with get_connection(self.db_path) as connection:
                connection.execute(
                    """
                    INSERT INTO tickets (
                        id, title, description,
                        author_id, executor_id,
                        priority, status, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ticket.id,
                        ticket.title,
                        ticket.description,
                        ticket.author_id,
                        ticket.executor_id,
                        ticket.priority,
                        ticket.status.value,
                        ticket.created_at.isoformat()
                    )
                )

                connection.executemany(
                    """
                    INSERT INTO comments
                    (ticket_id, content)
                    VALUES (?, ?)
                    """,
                    [
                        (ticket.id, comment)
                        for comment in ticket.comments
                    ]
                )

        except sqlite3.IntegrityError as error:
            raise ValueError("Invalid or duplicate ticket") from error

        return ticket

    def get_ticket(self, ticket_id: int):
        with get_connection(self.db_path) as connection:
            row = connection.execute(
                "SELECT * FROM tickets WHERE id = ?",
                (ticket_id,)
            ).fetchone()

            return self._to_ticket(connection, row)

    def list_tickets(self):
        with get_connection(self.db_path) as connection:
            rows = connection.execute(
                "SELECT * FROM tickets ORDER BY id"
            ).fetchall()

            return [
                self._to_ticket(connection, row)
                for row in rows
            ]

    def next_id(self) -> int:
        with get_connection(self.db_path) as connection:
            return connection.execute(
                "SELECT COALESCE(MAX(id), 0) + 1 FROM tickets"
            ).fetchone()[0]

    def update_ticket(self, ticket: Ticket) -> Ticket:
        with get_connection(self.db_path) as connection:
            cursor = connection.execute(
                """
                UPDATE tickets
                SET title = ?,
                    description = ?,
                    author_id = ?,
                    executor_id = ?,
                    priority = ?,
                    status = ?
                WHERE id = ?
                """,
                (
                    ticket.title,
                    ticket.description,
                    ticket.author_id,
                    ticket.executor_id,
                    ticket.priority,
                    ticket.status.value,
                    ticket.id
                )
            )

            if cursor.rowcount == 0:
                raise LookupError("Ticket not found")

            connection.execute(
                "DELETE FROM comments WHERE ticket_id = ?",
                (ticket.id,)
            )

            connection.executemany(
                """
                INSERT INTO comments
                (ticket_id, content)
                VALUES (?, ?)
                """,
                [
                    (ticket.id, comment)
                    for comment in ticket.comments
                ]
            )

        return ticket

