from backend.core.models import Ticket, Status


class RequestService:
    def create_request(
        self,
        title: str,
        description: str,
        author_id: int,
        priority: str = "normal"
    ) -> Ticket:
        raise NotImplementedError

    def get_request(self, ticket_id: int) -> Ticket:
        raise NotImplementedError

    def change_status(
        self, ticket_id: int, status: Status
    ) -> Ticket:
        raise NotImplementedError

    def assign_executor(
        self, ticket_id: int, executor_id: int
    ) -> Ticket:
        raise NotImplementedError

    def add_comment(
        self, ticket_id: int, text: str
    ) -> Ticket:
        raise NotImplementedError
