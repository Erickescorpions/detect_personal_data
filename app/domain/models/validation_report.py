from dataclasses import dataclass, field
from typing import Dict, List

from app.domain.models.severity import Severity
from .detection_result import DetectionResult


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
class ReportItem:
    cell: str
    row: int
    column: str
    detections: List[DetectionResult] = field(default_factory=list)
    # summary: ReportSummary = field(default_factory=ReportSummary)

    @staticmethod
    def from_dict(data):
        detections_data = data.get("detections")

        if detections_data is None:
            detections_data = []

        print("Detections data:", detections_data)  # Debugging line

        detections = [DetectionResult(**d) for d in detections_data]

        return ReportItem(
            cell=data["cell"],
            row=data["row"],
            column=data["column"],
            # message=data["message"],
            detections=detections,
        )


@dataclass
class FormatIssue:
    message: str
    severity: Severity = Severity.LOW


@dataclass
class SheetReport:
    summary: ReportSummary = field(default_factory=ReportSummary)
    # reporte de validacion de la hoja, ubicacion, observaciones, datos personales, etc.
    categorias: Dict[str, List[ReportItem]] = field(default_factory=dict)
    # solo strings
    # reporte de violaciones de formato, orden, uso de comas, etc.
    formato: List[FormatIssue] = field(default_factory=list)

    def add(self, category: str, item: ReportItem):
        self.categorias.setdefault(category, []).append(item)
        # self.summary.add_item(item.severity)

    def add_format_error(self, message: str, severity: Severity = Severity.LOW):
        self.formato.append(FormatIssue(message=message, severity=severity))
        # self.summary.add_item(severity)

    @staticmethod
    def from_dict(data):
        categorias = {
            k: [ReportItem.from_dict(i) for i in v]
            for k, v in data.get("categorias", {}).items()
        }

        formato = [
            FormatIssue(message=f["message"], severity=Severity[f["severity"].upper()])
            for f in data.get("formato", [])
        ]

        summary = [
            ReportSummary(
                total_errors=data.get("summary", {}).get("total_errors", 0),
                total_low=data.get("summary", {}).get("total_low", 0),
                total_medium=data.get("summary", {}).get("total_medium", 0),
                total_high=data.get("summary", {}).get("total_high", 0),
            )
        ]

        return SheetReport(categorias=categorias, formato=formato, summary=summary)
