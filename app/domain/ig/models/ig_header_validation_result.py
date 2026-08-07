from dataclasses import dataclass, field

from app.domain.models.validation_issue import ValidationIssue


@dataclass
class HeaderAnalyzerResult:
    headers_map: dict[str, int]
    data_row_start: int
    errors: list[ValidationIssue] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0
