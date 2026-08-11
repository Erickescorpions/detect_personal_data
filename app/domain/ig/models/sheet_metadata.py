from dataclasses import dataclass, field
from datetime import datetime

from app.domain.models.validation_report import Observation


@dataclass
class SheetMetadata:
    fondo: str = ""
    university_area: str = ""
    university_area_code: str = ""
    file_type: str = ""
    producer_area: str = ""
    producer_key: str = ""
    delivery_date: datetime | None = None

    observations: list[Observation] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.observations) == 0
