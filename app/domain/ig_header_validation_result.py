from dataclasses import dataclass

@dataclass
class HeaderValidationResult:
    is_valid: bool
    headers_map: dict[str, int]
    data_row_start: int
