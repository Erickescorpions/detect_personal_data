from dataclasses import dataclass

@dataclass
class ValidationIssue:
    category: str
    message: str
    row: int
    column: int