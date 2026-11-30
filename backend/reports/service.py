from datetime import datetime


class ReportService:
    def get_status_summary(self) -> dict:
        raise NotImplementedError

    def get_period_report(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> dict:
        raise NotImplementedError
