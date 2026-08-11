from dataclasses import dataclass, field

from app.domain.models.validation_report import Observation


@dataclass
class HeaderAnalyzerResult:
    headers_map: dict[str, int]
    data_row_start: int

    observations: list[Observation] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.observations) == 0
