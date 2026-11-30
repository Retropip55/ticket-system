from backend.core.models import Ticket


class NotificationService:
    def send_status_notice(self, ticket: Ticket) -> None:
        raise NotImplementedError

    def send_assignment_notice(self, ticket: Ticket) -> None:
        raise NotImplementedError

