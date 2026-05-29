from dataclasses import dataclass, field

from app.domain.models.severity import Severity


@dataclass
class DetectionResult:
    type: str
    matches: list[str]
    severity: Severity
    message: str | None = None