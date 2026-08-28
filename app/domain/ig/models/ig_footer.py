from dataclasses import dataclass, field

from app.domain.models.validation_report import Observation


@dataclass
class IGFooter:
    pages: int | None = None
    expedientes: int | None = None
    years: str | None = None
    boxes: str | int | None = None
    weight: float | None = None
    size: float | None = None

    observations: list[Observation] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return self.observations is None or len(self.observations) == 0
