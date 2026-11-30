import pytest

from backend.core.models import User, Ticket, Status


def test_create_user():
    user = User(1, "alex", "test_hash")
    assert user.username == "alex"
    assert user.role == "user"


def test_invalid_username():
    with pytest.raises(ValueError):
        User(1, "", "test_hash")


def test_invalid_role():
    with pytest.raises(ValueError):
        User(1, "alex", "test_hash", "unknown")


def test_create_ticket():
    ticket = Ticket(1, "Printer", "Printer error", 1)
    assert ticket.status == Status.NEW
    assert ticket.priority == "normal"


def test_invalid_ticket_title():
    with pytest.raises(ValueError):
        Ticket(1, "", "Description", 1)


def test_invalid_priority():
    with pytest.raises(ValueError):
        Ticket(1, "Test", "Description", 1, "unknown")


def test_change_status():
    ticket = Ticket(1, "Test", "Description", 1)
    ticket.change_status(Status.IN_PROGRESS)
    assert ticket.status == Status.IN_PROGRESS


def test_add_comment():
    ticket = Ticket(1, "Test", "Description", 1)
    ticket.add_comment("Comment")
    assert ticket.comments == ["Comment"]


def test_empty_comment():
    ticket = Ticket(1, "Test", "Description", 1)
    with pytest.raises(ValueError):
        ticket.add_comment("")


def test_assign_executor():
    ticket = Ticket(1, "Test", "Description", 1)
    ticket.assign_executor(2)
    assert ticket.executor_id == 2


def test_ticket_serialization():
    ticket = Ticket(1, "Test", "Description", 1)
    data = ticket.to_dict()
    assert data["id"] == 1
    assert data["title"] == "Test"
    assert data["status"] == "new"
