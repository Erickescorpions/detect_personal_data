from app.domain.parsing.tokens import PC_BRANDS
import re

class ComputerNameDetector:
    def detect(self, text: str) -> list[str]:
        matches = []
        for item in PC_BRANDS:
            pattern = rf"\b{re.escape(item)}\b"
            if re.search(pattern, text, re.IGNORECASE):
                matches.append(item)
        return matches

    