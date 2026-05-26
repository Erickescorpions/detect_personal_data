from dataclasses import dataclass
from .detection_payload import DetectionPayload

@dataclass
class ValidationIssue:
    category: str
    message: str
    row: int
    column: int
    detections: list[DetectionPayload] | None = None