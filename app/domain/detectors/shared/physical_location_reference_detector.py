from app.domain.ig.parsing.tokens import (
    FURNITURE,
    FURNITURE_DESCRIPTORS,
    SPACIAL_INDICATORS,
    LOCATION_UNITS,
)
import re


class PhysicalLocationReferenceDetector:

    def __init__(self):
        self.furniture_regex = "|".join(map(re.escape, FURNITURE))
        self.descriptor_regex = "|".join(map(re.escape, FURNITURE_DESCRIPTORS))
        self.spatial_regex = "|".join(map(re.escape, SPACIAL_INDICATORS))
        self.location_unit_regex = "|".join(map(re.escape, LOCATION_UNITS))

    def detect(self, text: str) -> list[str]:
        has_match = False

        if re.search(
            rf"\b(?:{self.furniture_regex})\s+(?:{self.descriptor_regex})\b",
            text,
            re.IGNORECASE,
        ):
            has_match = True

        if re.search(
            rf"\b(?:{self.furniture_regex})\s+\d+(?:/\d+)?\b",
            text,
            re.IGNORECASE,
        ):
            has_match = True

        if re.search(
            rf"\b(?:{self.location_unit_regex})\s+[A-Z0-9/-]+\b",
            text,
            re.IGNORECASE,
        ):
            has_match = True

        if re.search(
            rf"\b(?:{self.spatial_regex})\b",
            text,
            re.IGNORECASE,
        ):
            has_match = True

        return [text] if has_match else []
