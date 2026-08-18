from dataclasses import dataclass
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity


@dataclass
class DetectionResult:
    matches: list[str]
    severity: Severity
    type: FindingType = FindingType.NO_IDENTIFICADO
    message: str | None = None
