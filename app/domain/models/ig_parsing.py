from dataclasses import dataclass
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
    # analysis_fragments: List[str]
    # text_without_area: str
    tokens: List[str]
    errors: List[str]
