from datetime import datetime

from backend.core.models import Ticket, Status, Priority
from backend.data_access.repositories import TicketRepository


class ReportService:
    def __init__(self, repository: TicketRepository):
        self.repository = repository

    def _build_summary(self, tickets: list[Ticket]) -> dict:
        by_status = {
            status.value: 0 for status in Status
        }

        by_priority = {
            priority.value: 0 for priority in Priority
        }

        for ticket in tickets:
            by_status[ticket.status.value] += 1
            by_priority[ticket.priority] += 1

        total = len(tickets)
        completed = by_status[Status.COMPLETED.value]

        completion_rate = (
            round(completed / total * 100, 2)
            if total else 0.0
        )

        return {
            "total": total,
            "completed": completed,
            "completion_rate": completion_rate,
            "by_status": by_status,
            "by_priority": by_priority
        }

    def get_status_summary(self) -> dict:
        return self._build_summary(
            self.repository.list_tickets()
        )

    def get_period_report(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> dict:

        if start_date > end_date:
            raise ValueError("Invalid date range")

        tickets = [
            ticket
            for ticket in self.repository.list_tickets()
            if start_date <= ticket.created_at <= end_date
        ]

        result = self._build_summary(tickets)
        result["start_date"] = start_date.isoformat()
        result["end_date"] = end_date.isoformat()

        return result

    def get_executor_summary(self) -> dict:
        result = {}

        for ticket in self.repository.list_tickets():
            if ticket.executor_id is not None:
                executor_id = ticket.executor_id

                if executor_id not in result:
                    result[executor_id] = {
                        "total": 0,
                        "completed": 0
                    }

                result[executor_id]["total"] += 1

                if ticket.status == Status.COMPLETED:
                    result[executor_id]["completed"] += 1

        return result
