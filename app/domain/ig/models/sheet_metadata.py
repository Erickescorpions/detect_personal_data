from dataclasses import dataclass, field
from datetime import datetime

from app.domain.models.detection_result import DetectionResult
from app.domain.models.validation_issue import ValidationIssue


@dataclass
class SheetMetadata:
    errors: list[ValidationIssue] = field(default_factory=list)

    fondo: str = ""
    university_area: str = ""
    university_area_code: str = ""
    file_type: str = ""
    producer_area: str = ""
    producer_key: str = ""
    delivery_date: datetime | None = None

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0
