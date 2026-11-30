from backend.core.models import User, Ticket


class UserRepository:
    def __init__(self):
        self._users: dict[str, User] = {}

    def add_user(self, user: User) -> User:
        if user.username in self._users:
            raise ValueError("Username already exists")

        if any(u.id == user.id for u in self._users.values()):
            raise ValueError("User ID already exists")

        self._users[user.username] = user
        return user

    def get_user(self, username: str) -> User | None:
        return self._users.get(username)

    def get_user_by_id(self, user_id: int) -> User | None:
        for user in self._users.values():
            if user.id == user_id:
                return user
        return None

    def list_users(self) -> list[User]:
        return list(self._users.values())

    def next_id(self) -> int:
        return max(
            (user.id for user in self._users.values()),
            default=0
        ) + 1


class TicketRepository:
    def __init__(self):
        self._tickets: dict[int, Ticket] = {}

    def add_ticket(self, ticket: Ticket) -> Ticket:
        if ticket.id in self._tickets:
            raise ValueError("Ticket ID already exists")

        self._tickets[ticket.id] = ticket
        return ticket

    def get_ticket(self, ticket_id: int) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def list_tickets(self) -> list[Ticket]:
        return list(self._tickets.values())

    def update_ticket(self, ticket: Ticket) -> Ticket:
        if ticket.id not in self._tickets:
            raise LookupError("Ticket not found")

        self._tickets[ticket.id] = ticket
        return ticket

    def next_id(self) -> int:
        return max(self._tickets.keys(), default=0) + 1
