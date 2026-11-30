from backend.core.models import Ticket, Status
from backend.data_access.repositories import (
    UserRepository,
    TicketRepository
)
from backend.notifications.service import NotificationService


class RequestService:
    def __init__(
        self,
        ticket_repository: TicketRepository,
        user_repository: UserRepository,
        notifications: NotificationService
    ):
        self.ticket_repository = ticket_repository
        self.user_repository = user_repository
        self.notifications = notifications

    def create_request(
        self,
        title: str,
        description: str,
        author_id: int,
        priority: str = "normal"
    ) -> Ticket:

        if self.user_repository.get_user_by_id(author_id) is None:
            raise LookupError("Author not found")

        ticket = Ticket(
            id=self.ticket_repository.next_id(),
            title=title,
            description=description,
            author_id=author_id,
            priority=priority
        )

        return self.ticket_repository.add_ticket(ticket)

    def get_request(self, ticket_id: int) -> Ticket:
        ticket = self.ticket_repository.get_ticket(ticket_id)

        if ticket is None:
            raise LookupError("Ticket not found")

        return ticket

    def list_requests(self) -> list[Ticket]:
        return self.ticket_repository.list_tickets()

    def change_status(
        self, ticket_id: int, status: Status
    ) -> Ticket:
        ticket = self.get_request(ticket_id)
        ticket.change_status(status)

        self.ticket_repository.update_ticket(ticket)
        self.notifications.send_status_notice(ticket)

        return ticket

    def assign_executor(
        self, ticket_id: int, executor_id: int
    ) -> Ticket:

        executor = self.user_repository.get_user_by_id(
            executor_id
        )

        if executor is None:
            raise LookupError("Executor not found")

        if executor.role not in ("specialist", "admin"):
            raise PermissionError("Invalid executor role")

        ticket = self.get_request(ticket_id)
        ticket.assign_executor(executor_id)

        self.ticket_repository.update_ticket(ticket)
        self.notifications.send_assignment_notice(ticket)

        return ticket

    def add_comment(
        self, ticket_id: int, text: str
    ) -> Ticket:
        ticket = self.get_request(ticket_id)
        ticket.add_comment(text)

        return self.ticket_repository.update_ticket(ticket)

    def filter_by_status(self, status: Status) -> list[Ticket]:
        status = Status(status)

        return [
            ticket for ticket in self.list_requests()
            if ticket.status == status
        ]

    def get_user_requests(self, user_id: int) -> list[Ticket]:
        return [
            ticket for ticket in self.list_requests()
            if ticket.author_id == user_id
        ]
