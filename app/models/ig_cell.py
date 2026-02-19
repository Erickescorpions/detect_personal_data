from dataclasses import dataclass

@dataclass
class IGCell:
    data: str
    has_specific_location: bool = False
    suggestion_message: str | None = None