from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SheetMetadata:
    errors: list[str] = field(default_factory=list)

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
