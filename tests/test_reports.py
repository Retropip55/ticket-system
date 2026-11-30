import pytest

from datetime import datetime

from backend.core.models import Ticket, Status
from backend.data_access.repositories import TicketRepository
from backend.reports.service import ReportService


@pytest.fixture
def repository():
    return TicketRepository()


@pytest.fixture
def service(repository):
    return ReportService(repository)


def test_empty_summary(service):
    result = service.get_status_summary()

    assert result["total"] == 0
    assert result["completed"] == 0
    assert result["completion_rate"] == 0.0


def test_total_tickets(service, repository):
    repository.add_ticket(
        Ticket(1, "First", "Description", 1)
    )
    repository.add_ticket(
        Ticket(2, "Second", "Description", 1)
    )

    assert service.get_status_summary()["total"] == 2


def test_completed_tickets(service, repository):
    ticket = Ticket(1, "Test", "Description", 1)
    ticket.change_status(Status.COMPLETED)
    repository.add_ticket(ticket)

    assert service.get_status_summary()["completed"] == 1


def test_completion_rate(service, repository):
    first = Ticket(1, "First", "Description", 1)
    first.change_status(Status.COMPLETED)

    repository.add_ticket(first)
    repository.add_ticket(
        Ticket(2, "Second", "Description", 1)
    )

    assert service.get_status_summary()["completion_rate"] == 50.0


def test_status_summary(service, repository):
    repository.add_ticket(
        Ticket(1, "First", "Description", 1)
    )

    ticket = Ticket(2, "Second", "Description", 1)
    ticket.change_status(Status.IN_PROGRESS)
    repository.add_ticket(ticket)

    result = service.get_status_summary()

    assert result["by_status"]["new"] == 1
    assert result["by_status"]["in_progress"] == 1


def test_priority_summary(service, repository):
    repository.add_ticket(
        Ticket(1, "First", "Description", 1, "high")
    )
    repository.add_ticket(
        Ticket(2, "Second", "Description", 1, "critical")
    )

    result = service.get_status_summary()

    assert result["by_priority"]["high"] == 1
    assert result["by_priority"]["critical"] == 1


def test_period_report(service, repository):
    first = Ticket(1, "First", "Description", 1)
    first.created_at = datetime(2026, 1, 10)

    second = Ticket(2, "Second", "Description", 1)
    second.created_at = datetime(2026, 2, 10)

    repository.add_ticket(first)
    repository.add_ticket(second)

    result = service.get_period_report(
        datetime(2026, 1, 1),
        datetime(2026, 1, 31)
    )

    assert result["total"] == 1


def test_invalid_period(service):
    with pytest.raises(ValueError):
        service.get_period_report(
            datetime(2026, 2, 1),
            datetime(2026, 1, 1)
        )


def test_empty_period(service):
    result = service.get_period_report(
        datetime(2026, 1, 1),
        datetime(2026, 1, 31)
    )

    assert result["total"] == 0


def test_period_boundaries(service, repository):
    ticket = Ticket(1, "Test", "Description", 1)
    ticket.created_at = datetime(2026, 1, 1)
    repository.add_ticket(ticket)

    result = service.get_period_report(
        datetime(2026, 1, 1),
        datetime(2026, 1, 1)
    )

    assert result["total"] == 1


def test_executor_summary(service, repository):
    first = Ticket(1, "First", "Description", 1)
    first.assign_executor(2)
    first.change_status(Status.COMPLETED)

    second = Ticket(2, "Second", "Description", 1)
    second.assign_executor(2)

    repository.add_ticket(first)
    repository.add_ticket(second)

    result = service.get_executor_summary()

    assert result[2]["total"] == 2
    assert result[2]["completed"] == 1


def test_unassigned_tickets(service, repository):
    repository.add_ticket(
        Ticket(1, "Test", "Description", 1)
    )

    assert service.get_executor_summary() == {}
