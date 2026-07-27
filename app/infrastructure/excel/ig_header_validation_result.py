from dataclasses import dataclass, field


@dataclass
class HeaderAnalyzerResult:
    headers_map: dict[str, int]
    data_row_start: int
    errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0
