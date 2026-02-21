from dataclasses import dataclass

@dataclass
class IGCell:
    data: str
    has_specific_location: bool = False
    is_valid: bool = True
    suggestion_message: str | None = None