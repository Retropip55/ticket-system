import pytest

from backend.core.models import Ticket, Status
from backend.notifications.service import NotificationService


@pytest.fixture
def service():
    return NotificationService()


@pytest.fixture
def ticket():
    return Ticket(1, "Printer", "Printer error", 1)


def test_status_notification(service, ticket):
    ticket.change_status(Status.IN_PROGRESS)
    service.send_status_notice(ticket)

    notices = service.list_notifications(1)
    assert len(notices) == 1
    assert "in_progress" in notices[0].message


def test_status_recipient(service, ticket):
    service.send_status_notice(ticket)
    notice = service.list_notifications(1)[0]

    assert notice.recipient_id == ticket.author_id


def test_assignment_notification(service, ticket):
    ticket.assign_executor(2)
    service.send_assignment_notice(ticket)

    notices = service.list_notifications(2)
    assert len(notices) == 1
    assert notices[0].ticket_id == ticket.id


def test_assignment_without_executor(service, ticket):
    with pytest.raises(ValueError):
        service.send_assignment_notice(ticket)


def test_empty_notifications(service):
    assert service.list_notifications(1) == []


def test_notification_isolation(service, ticket):
    service.send_status_notice(ticket)

    assert len(service.list_notifications(1)) == 1
    assert service.list_notifications(2) == []


def test_default_unread(service, ticket):
    service.send_status_notice(ticket)
    notice = service.list_notifications(1)[0]

    assert notice.is_read is False


def test_count_unread(service, ticket):
    service.send_status_notice(ticket)
    service.send_status_notice(ticket)

    assert service.count_unread(1) == 2


def test_mark_all_as_read(service, ticket):
    service.send_status_notice(ticket)
    service.mark_all_as_read(1)

    assert service.count_unread(1) == 0
    assert service.list_notifications(1)[0].is_read


def test_mark_read_isolation(service, ticket):
    ticket.assign_executor(2)

    service.send_status_notice(ticket)
    service.send_assignment_notice(ticket)

    service.mark_all_as_read(1)

    assert service.count_unread(1) == 0
    assert service.count_unread(2) == 1

