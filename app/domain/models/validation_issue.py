from dataclasses import dataclass
from .detection_result import DetectionResult


@dataclass
class ValidationIssue:
    category: str
    message: str
    row: int
    column: int
    detections: list[DetectionResult] | None = None
