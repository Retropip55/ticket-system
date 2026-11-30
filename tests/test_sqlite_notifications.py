import pytest

from backend.core.models import User, Ticket, Status

from backend.data_access.sqlite_repositories import (
    SQLiteUserRepository,
    SQLiteTicketRepository
)

from backend.notifications.sqlite_service import (
    SQLiteNotificationService
)


@pytest.fixture
def storage(tmp_path):
    db = tmp_path / "notifications.db"

    users = SQLiteUserRepository(db)
    tickets = SQLiteTicketRepository(db)

    users.add_user(
        User(1, "employee", "test_hash")
    )

    users.add_user(
        User(2, "specialist", "test_hash", "specialist")
    )

    ticket = Ticket(
        1,
        "Printer",
        "Printer error",
        1
    )

    ticket.assign_executor(2)
    tickets.add_ticket(ticket)

    service = SQLiteNotificationService(db)

    return db, ticket, service


def test_status_notification(storage):
    db, ticket, service = storage

    ticket.change_status(Status.IN_PROGRESS)
    service.send_status_notice(ticket)

    assert len(service.list_notifications(1)) == 1


def test_assignment_notification(storage):
    db, ticket, service = storage

    service.send_assignment_notice(ticket)

    assert len(service.list_notifications(2)) == 1


def test_notification_persistence(storage):
    db, ticket, service = storage

    service.send_status_notice(ticket)

    restored = SQLiteNotificationService(db)

    assert len(restored.list_notifications(1)) == 1


def test_recipient_isolation(storage):
    db, ticket, service = storage

    service.send_status_notice(ticket)

    assert service.list_notifications(2) == []


def test_default_unread(storage):
    db, ticket, service = storage

    service.send_status_notice(ticket)

    notification = service.list_notifications(1)[0]

    assert notification.is_read is False


def test_unread_count(storage):
    db, ticket, service = storage

    service.send_status_notice(ticket)
    service.send_status_notice(ticket)

    assert service.count_unread(1) == 2


def test_mark_as_read(storage):
    db, ticket, service = storage

    service.send_status_notice(ticket)
    service.mark_all_as_read(1)

    assert service.count_unread(1) == 0


def test_read_status_persistence(storage):
    db, ticket, service = storage

    service.send_status_notice(ticket)
    service.mark_all_as_read(1)

    restored = SQLiteNotificationService(db)

    assert restored.list_notifications(1)[0].is_read


def test_russian_message(storage):
    db, ticket, service = storage

    ticket.change_status(Status.COMPLETED)
    service.send_status_notice(ticket)

    notification = service.list_notifications(1)[0]

    assert "Выполнена" in notification.message


def test_assignment_without_executor(storage):
    db, ticket, service = storage

    ticket.executor_id = None

    with pytest.raises(ValueError):
        service.send_assignment_notice(ticket)

