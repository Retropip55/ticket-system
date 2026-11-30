from backend.core.models import User, Ticket


class UserRepository:
    def add_user(self, user: User) -> User:
        raise NotImplementedError

    def get_user(self, username: str) -> User | None:
        raise NotImplementedError


class TicketRepository:
    def add_ticket(self, ticket: Ticket) -> Ticket:
        raise NotImplementedError

    def get_ticket(self, ticket_id: int) -> Ticket | None:
        raise NotImplementedError

    def list_tickets(self) -> list[Ticket]:
        raise NotImplementedError

    def update_ticket(self, ticket: Ticket) -> Ticket:
        raise NotImplementedError
