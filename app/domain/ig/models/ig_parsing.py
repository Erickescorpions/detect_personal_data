from dataclasses import dataclass, field
from typing import List

from app.domain.models.detection_result import DetectionResult


@dataclass
class SupportMatch:
    canonical: str
    category: str
    raw: str


@dataclass
class ParseResult:
    area: str | None
    supports: List[SupportMatch]
    tokens: List[str]
    detections: List[DetectionResult]
