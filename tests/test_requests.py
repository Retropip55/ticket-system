import pytest

from backend.core.models import User, Status
from backend.data_access.repositories import (
    UserRepository,
    TicketRepository
)
from backend.notifications.service import NotificationService
from backend.requests.service import RequestService


@pytest.fixture
def service():
    users = UserRepository()
    users.add_user(User(1, "alex", "demo_hash"))
    users.add_user(User(2, "max", "demo_hash", "specialist"))
    users.add_user(User(3, "admin", "demo_hash", "admin"))

    return RequestService(
        TicketRepository(),
        users,
        NotificationService()
    )


def test_create_request(service):
    ticket = service.create_request(
        "Printer", "Printer error", 1
    )
    assert ticket.id == 1
    assert ticket.status == Status.NEW


def test_unknown_author(service):
    with pytest.raises(LookupError):
        service.create_request("Test", "Description", 999)


def test_empty_title(service):
    with pytest.raises(ValueError):
        service.create_request("", "Description", 1)


def test_invalid_priority(service):
    with pytest.raises(ValueError):
        service.create_request(
            "Test", "Description", 1, "unknown"
        )


def test_get_request(service):
    ticket = service.create_request("Test", "Description", 1)
    assert service.get_request(ticket.id) == ticket


def test_missing_request(service):
    with pytest.raises(LookupError):
        service.get_request(999)


def test_list_requests(service):
    service.create_request("First", "Description", 1)
    service.create_request("Second", "Description", 1)

    assert len(service.list_requests()) == 2


def test_change_status(service):
    ticket = service.create_request("Test", "Description", 1)

    service.change_status(ticket.id, Status.IN_PROGRESS)

    assert ticket.status == Status.IN_PROGRESS


def test_status_notification(service):
    ticket = service.create_request("Test", "Description", 1)
    service.change_status(ticket.id, Status.COMPLETED)

    notices = service.notifications.list_notifications(1)

    assert len(notices) == 1
    assert "completed" in notices[0].message


def test_assign_executor(service):
    ticket = service.create_request("Test", "Description", 1)
    service.assign_executor(ticket.id, 2)

    assert ticket.executor_id == 2


def test_assign_admin(service):
    ticket = service.create_request("Test", "Description", 1)
    service.assign_executor(ticket.id, 3)

    assert ticket.executor_id == 3


def test_unknown_executor(service):
    ticket = service.create_request("Test", "Description", 1)

    with pytest.raises(LookupError):
        service.assign_executor(ticket.id, 999)


def test_invalid_executor_role(service):
    ticket = service.create_request("Test", "Description", 1)

    with pytest.raises(PermissionError):
        service.assign_executor(ticket.id, 1)


def test_assignment_notification(service):
    ticket = service.create_request("Test", "Description", 1)
    service.assign_executor(ticket.id, 2)

    notices = service.notifications.list_notifications(2)

    assert len(notices) == 1
    assert notices[0].ticket_id == ticket.id


def test_add_comment(service):
    ticket = service.create_request("Test", "Description", 1)
    service.add_comment(ticket.id, "Working on it")

    assert ticket.comments == ["Working on it"]


def test_empty_comment(service):
    ticket = service.create_request("Test", "Description", 1)

    with pytest.raises(ValueError):
        service.add_comment(ticket.id, "")


def test_filter_by_status(service):
    first = service.create_request("First", "Description", 1)
    service.create_request("Second", "Description", 1)

    service.change_status(first.id, Status.COMPLETED)

    result = service.filter_by_status(Status.COMPLETED)

    assert len(result) == 1
    assert result[0].id == first.id


def test_get_user_requests(service):
    service.create_request("First", "Description", 1)
    service.create_request("Second", "Description", 2)

    result = service.get_user_requests(1)

    assert len(result) == 1
    assert result[0].author_id == 1
