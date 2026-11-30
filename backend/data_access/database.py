import sqlite3

from pathlib import Path
from contextlib import contextmanager


BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = BASE_DIR / "data" / "ticket_system.db"


@contextmanager
def get_connection(db_path=DATABASE_PATH):
    db_path = Path(db_path)

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        db_path,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        yield connection

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def init_database(db_path=DATABASE_PATH):

    with get_connection(db_path) as connection:

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
                    CHECK (
                        role IN (
                            'user',
                            'specialist',
                            'admin'
                        )
                    )
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,

                author_id INTEGER NOT NULL,
                executor_id INTEGER,

                priority TEXT NOT NULL DEFAULT 'normal'
                    CHECK (
                        priority IN (
                            'low',
                            'normal',
                            'high',
                            'critical'
                        )
                    ),

                status TEXT NOT NULL DEFAULT 'new'
                    CHECK (
                        status IN (
                            'new',
                            'in_progress',
                            'waiting',
                            'completed',
                            'rejected'
                        )
                    ),

                created_at TEXT NOT NULL,

                FOREIGN KEY (author_id)
                    REFERENCES users(id),

                FOREIGN KEY (executor_id)
                    REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                ticket_id INTEGER NOT NULL,
                content TEXT NOT NULL,

                FOREIGN KEY (ticket_id)
                    REFERENCES tickets(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY,
                ticket_id INTEGER NOT NULL,
                recipient_id INTEGER NOT NULL,

                message TEXT NOT NULL,
                created_at TEXT NOT NULL,

                is_read INTEGER NOT NULL DEFAULT 0
                    CHECK (is_read IN (0, 1)),

                FOREIGN KEY (ticket_id)
                    REFERENCES tickets(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (recipient_id)
                    REFERENCES users(id)
            );

            CREATE INDEX IF NOT EXISTS idx_tickets_author
                ON tickets(author_id);

            CREATE INDEX IF NOT EXISTS idx_tickets_executor
                ON tickets(executor_id);

            CREATE INDEX IF NOT EXISTS idx_tickets_status
                ON tickets(status);

            CREATE INDEX IF NOT EXISTS idx_comments_ticket
                ON comments(ticket_id);

            CREATE INDEX IF NOT EXISTS idx_notifications_user
                ON notifications(recipient_id, is_read);
        """)


if __name__ == "__main__":
    init_database()

    print("Database initialized successfully")
    print("Database path:", DATABASE_PATH)
