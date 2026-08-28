from dataclasses import dataclass
from .detection_result import DetectionResult


@dataclass
class ValidationIssue:
    category: str
    row: int = 0
    column: int = 0
    message: str = ""
    detections: list[DetectionResult] | None = None
