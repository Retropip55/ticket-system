import pytest

from backend.core.models import User, Ticket, Status
from backend.data_access.repositories import (
    UserRepository,
    TicketRepository
)


def test_add_user():
    repo = UserRepository()
    user = User(1, "alex", "test_hash")
    assert repo.add_user(user) == user


def test_get_user():
    repo = UserRepository()
    repo.add_user(User(1, "alex", "test_hash"))
    assert repo.get_user("alex").id == 1


def test_missing_user():
    repo = UserRepository()
    assert repo.get_user("unknown") is None


def test_duplicate_username():
    repo = UserRepository()
    repo.add_user(User(1, "alex", "test_hash"))

    with pytest.raises(ValueError):
        repo.add_user(User(2, "alex", "test_hash"))


def test_duplicate_user_id():
    repo = UserRepository()
    repo.add_user(User(1, "alex", "test_hash"))

    with pytest.raises(ValueError):
        repo.add_user(User(1, "max", "test_hash"))


def test_get_user_by_id():
    repo = UserRepository()
    repo.add_user(User(1, "alex", "test_hash"))
    assert repo.get_user_by_id(1).username == "alex"


def test_list_users():
    repo = UserRepository()
    repo.add_user(User(1, "alex", "test_hash"))
    repo.add_user(User(2, "max", "test_hash"))
    assert len(repo.list_users()) == 2


def test_next_user_id():
    repo = UserRepository()
    assert repo.next_id() == 1
    repo.add_user(User(1, "alex", "test_hash"))
    assert repo.next_id() == 2


def test_add_ticket():
    repo = TicketRepository()
    ticket = Ticket(1, "Printer", "Printer error", 1)
    assert repo.add_ticket(ticket) == ticket


def test_get_ticket():
    repo = TicketRepository()
    repo.add_ticket(Ticket(1, "Test", "Description", 1))
    assert repo.get_ticket(1).title == "Test"


def test_missing_ticket():
    repo = TicketRepository()
    assert repo.get_ticket(999) is None


def test_duplicate_ticket():
    repo = TicketRepository()
    repo.add_ticket(Ticket(1, "Test", "Description", 1))

    with pytest.raises(ValueError):
        repo.add_ticket(Ticket(1, "Second", "Description", 1))


def test_list_tickets():
    repo = TicketRepository()
    repo.add_ticket(Ticket(1, "First", "Description", 1))
    repo.add_ticket(Ticket(2, "Second", "Description", 1))
    assert len(repo.list_tickets()) == 2


def test_update_ticket():
    repo = TicketRepository()
    ticket = Ticket(1, "Test", "Description", 1)
    repo.add_ticket(ticket)

    ticket.change_status(Status.COMPLETED)
    repo.update_ticket(ticket)

    assert repo.get_ticket(1).status == Status.COMPLETED


def test_update_missing_ticket():
    repo = TicketRepository()

    with pytest.raises(LookupError):
        repo.update_ticket(Ticket(1, "Test", "Description", 1))


def test_next_ticket_id():
    repo = TicketRepository()
    assert repo.next_id() == 1
    repo.add_ticket(Ticket(1, "Test", "Description", 1))
    assert repo.next_id() == 2

