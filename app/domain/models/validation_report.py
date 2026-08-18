from dataclasses import dataclass, field
from typing import List

from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.shared.excel_utils import build_cell_reference


@dataclass
class ReportSummary:
    total_errors: int = 0
    total_low: int = 0
    total_medium: int = 0
    total_high: int = 0

    def add_item(self, severity: Severity):
        self.total_errors += 1
        if severity == Severity.LOW:
            self.total_low += 1
        elif severity == Severity.MEDIUM:
            self.total_medium += 1
        elif severity == Severity.HIGH:
            self.total_high += 1


@dataclass
class Observation:
    row: int = 0
    col: int = 0
    column_name: str | None = None
    register_number: str | None = None
    severity: Severity = Severity.LOW
    message: str = "<message>"
    type: FindingType = FindingType.NO_IDENTIFICADO
    matches: List[str] = field(default_factory=list)

    @property
    def cell(self) -> str:
        return build_cell_reference(self.row, self.col, 0)["cell"]


@dataclass
class SheetReport:
    sheet_name: str = "<sheet_name>"
    summary: ReportSummary = field(default_factory=ReportSummary)
    observations: List[Observation] = field(default_factory=list)

    def add(self, observation: Observation):
        self.observations.append(observation)
        self.summary.add_item(observation.severity)

    @property
    def is_empty(self) -> bool:
        return len(self.observations) == 0


@dataclass
class Report:
    sheet_reports: List[SheetReport] = field(default_factory=list)

    def add(self, sheet_name) -> SheetReport:
        sheet_report = SheetReport(sheet_name=sheet_name)
        self.sheet_reports.append(sheet_report)
        return sheet_report
