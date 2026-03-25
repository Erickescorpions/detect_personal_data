from dataclasses import dataclass, field
from typing import List


@dataclass
class SupportMatch:
    canonical: str
    category: str
    raw: str


@dataclass
class ParseResult:
    area: str | None
    supports: List[SupportMatch]
    analysis_fragments: List[str]
    text_without_area: str
    errors: List[str] = field(default_factory=list)
