from dataclasses import dataclass

@dataclass
class HeaderAnalyzerResult:
    is_valid: bool
    headers_map: dict[str, int]
    data_row_start: int
