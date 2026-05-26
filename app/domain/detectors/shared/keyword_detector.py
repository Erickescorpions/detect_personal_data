import re


class KeywordDetector:

    def __init__(self, keywords: list[str]):
        self.keywords = keywords

    def detect(self, text: str) -> list[str]:
        if not text:
            return []

        matches = []

        for keyword in self.keywords:
            pattern = rf"\b{re.escape(keyword)}\b"

            if re.search(pattern, text, re.IGNORECASE):
                matches.append(keyword)

        return matches