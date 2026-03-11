from dataclasses import dataclass

@dataclass
class IGCell:
    # data: str
    is_valid: bool = True
    suggestion_message: str | None = None