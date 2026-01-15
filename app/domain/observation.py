from dataclasses import dataclass
from typing import List, Any


@dataclass
class Observation:
    row: int
    column: int
    area: str
    support: str

    violation_type: str
    reason: str
    suggestion: str
    matches: List[Any]
