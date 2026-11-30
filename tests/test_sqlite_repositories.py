import pytest

from backend.core.models import User, Ticket, Status
from backend.data_access.sqlite_repositories import (
    SQLiteUserRepository,
    SQLiteTicketRepository
)


@pytest.fixture
def repositories(tmp_path):
    db = tmp_path / "test.db"

    users = SQLiteUserRepository(db)
    tickets = SQLiteTicketRepository(db)

    users.add_user(User(1, "employee", "test_hash"))
    users.add_user(
        User(2, "specialist", "test_hash", "specialist")
    )

    return db, users, tickets


def test_create_user(repositories):
    db, users, tickets = repositories

    users.add_user(User(3, "new_user", "test_hash"))

    assert users.get_user("new_user").id == 3


def test_user_persistence(repositories):
    db, users, tickets = repositories

    restored = SQLiteUserRepository(db)

    assert restored.get_user("employee").id == 1


def test_duplicate_user(repositories):
    db, users, tickets = repositories

    with pytest.raises(ValueError):
        users.add_user(User(3, "employee", "test_hash"))


def test_missing_user(repositories):
    db, users, tickets = repositories

    assert users.get_user("unknown") is None


def test_update_role(repositories):
    db, users, tickets = repositories

    user = users.get_user("employee")
    user.role = "specialist"

    users.update_user(user)

    restored = SQLiteUserRepository(db)

    assert restored.get_user("employee").role == "specialist"


def test_next_user_id(repositories):
    db, users, tickets = repositories

    assert users.next_id() == 3


def test_create_ticket(repositories):
    db, users, tickets = repositories

    ticket = Ticket(
        1, "Printer", "Printer error", 1
    )

    tickets.add_ticket(ticket)

    assert tickets.get_ticket(1).title == "Printer"


def test_ticket_persistence(repositories):
    db, users, tickets = repositories

    tickets.add_ticket(
        Ticket(1, "Printer", "Printer error", 1)
    )

    restored = SQLiteTicketRepository(db)

    assert restored.get_ticket(1).author_id == 1


def test_update_status(repositories):
    db, users, tickets = repositories

    ticket = Ticket(1, "Printer", "Printer error", 1)

    tickets.add_ticket(ticket)

    ticket.change_status(Status.IN_PROGRESS)

    tickets.update_ticket(ticket)

    restored = SQLiteTicketRepository(db)

    assert restored.get_ticket(1).status == Status.IN_PROGRESS


def test_assign_executor(repositories):
    db, users, tickets = repositories

    ticket = Ticket(1, "Printer", "Printer error", 1)

    tickets.add_ticket(ticket)

    ticket.assign_executor(2)

    tickets.update_ticket(ticket)

    restored = SQLiteTicketRepository(db)

    assert restored.get_ticket(1).executor_id == 2


def test_comment_persistence(repositories):
    db, users, tickets = repositories

    ticket = Ticket(1, "Printer", "Printer error", 1)

    tickets.add_ticket(ticket)

    ticket.add_comment("Problem resolved")

    tickets.update_ticket(ticket)

    restored = SQLiteTicketRepository(db)

    assert restored.get_ticket(1).comments == [
        "Problem resolved"
    ]


def test_missing_ticket(repositories):
    db, users, tickets = repositories

    assert tickets.get_ticket(999) is None


def test_next_ticket_id(repositories):
    db, users, tickets = repositories

    tickets.add_ticket(
        Ticket(1, "Printer", "Printer error", 1)
    )

    assert tickets.next_id() == 2


def test_invalid_author(repositories):
    db, users, tickets = repositories

    with pytest.raises(ValueError):
        tickets.add_ticket(
            Ticket(1, "Printer", "Printer error", 999)
        )
