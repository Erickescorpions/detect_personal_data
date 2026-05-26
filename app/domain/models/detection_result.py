from dataclasses import dataclass
from app.domain.models.severity import Severity

@dataclass
class DetectionResult:
    type: str
    matches: list[str]
    severity: Severity