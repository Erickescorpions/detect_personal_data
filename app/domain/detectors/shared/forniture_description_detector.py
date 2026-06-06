from app.domain.parsing.tokens import (
    FURNITURE,
    FURNITURE_DESCRIPTORS,
    FURNITURE_SPACIAL_INDICATORS,
    FURNITURE_PHYSICAL_SPACES
)
import re


class FornitureDescriptionDetector:
    def _detect_from_list(self, text: str, items: list[str]) -> list[str]:
        matches = []
        for item in items:
            pattern = rf"\b{re.escape(item)}\b"
            if re.search(pattern, text, re.IGNORECASE):
                matches.append(item)
        return matches

    def detect(self, text: str) -> list[str]:
        furniture_matches = self._detect_from_list(text, FURNITURE)
        if not furniture_matches:
            return []

        descriptor_matches = self._detect_from_list(text, FURNITURE_DESCRIPTORS)

        spatial_matches = self._detect_from_list(text, FURNITURE_SPACIAL_INDICATORS)
        physical_space_matches = self._detect_from_list(text, FURNITURE_PHYSICAL_SPACES)

        if descriptor_matches or spatial_matches:
            return [text]

        return []
