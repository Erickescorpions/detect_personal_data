from dataclasses import asdict
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.domain.models.validation_report import (
    Observation,
    Report,
    ReportSummary,
    SheetReport,
)


class ReportSerializer:
    @staticmethod
    def serialize(report: SheetReport | None) -> dict | None:
        if report is None or report.is_empty:
            return None

        return asdict(report)

    def deserialize(data: dict) -> Report:
        report = Report()

        for sheet_data in data["sheet_reports"]:
            sheet_report = SheetReport(
                sheet_name=sheet_data["sheet_name"],
                summary=ReportSummary(
                    total_errors=sheet_data["summary"]["total_errors"],
                    total_low=sheet_data["summary"]["total_low"],
                    total_medium=sheet_data["summary"]["total_medium"],
                    total_high=sheet_data["summary"]["total_high"],
                ),
            )

            for observation_data in sheet_data["observations"]:
                observation = Observation(
                    message=observation_data["message"],
                    type=FindingType(observation_data["type"]),
                    matches=observation_data["matches"],
                    severity=Severity(observation_data["severity"]),
                    row=observation_data.get("row"),
                    col=observation_data.get("col"),
                    register_number=observation_data.get("register_number"),
                    column_name=observation_data.get("column_name"),
                )
                sheet_report.observations.append(observation)

            report.sheet_reports.append(sheet_report)

        return report

    def deserialize_sheet(data: dict) -> SheetReport:
        sheet_report = SheetReport(
            sheet_name=data["sheet_name"],
            summary=ReportSummary(
                total_errors=data["summary"]["total_errors"],
                total_low=data["summary"]["total_low"],
                total_medium=data["summary"]["total_medium"],
                total_high=data["summary"]["total_high"],
            ),
        )

        for observation_data in data["observations"]:
            observation = Observation(
                message=observation_data["message"],
                type=FindingType(observation_data["type"]),
                matches=observation_data["matches"],
                severity=Severity(observation_data["severity"]),
                row=observation_data.get("row"),
                col=observation_data.get("col"),
                register_number=observation_data.get("register_number"),
                column_name=observation_data.get("column_name"),
            )
            sheet_report.observations.append(observation)

        return sheet_report
