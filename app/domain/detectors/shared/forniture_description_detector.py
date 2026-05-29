from app.domain.parsing.tokens import FURNITURE, FURNITURE_DESCRIPTORS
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
        descriptor_matches = self._detect_from_list(text, FURNITURE_DESCRIPTORS)

        if furniture_matches and descriptor_matches:
            return furniture_matches + descriptor_matches

        return []