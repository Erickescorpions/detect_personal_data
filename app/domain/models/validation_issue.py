from dataclasses import dataclass
from .detection_result import DetectionResult


@dataclass
class ValidationIssue:
    category: str
    row: int
    column: int
    message: str = ""
    detections: list[DetectionResult] | None = None
