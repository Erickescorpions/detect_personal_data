import re

from app.domain.ig.parsing.tokens import CLOUD_KEYWORDS, PATH_PATTERNS


class PathDetector:

    def detect(self, text: str) -> list[str]:

        if not text:
            return []

        matches = []

        for keyword in CLOUD_KEYWORDS:

            pattern = rf"\b{re.escape(keyword)}\b"

            if re.search(pattern, text, re.IGNORECASE):
                matches.append(keyword)

        for pattern in PATH_PATTERNS:
            found = re.findall(pattern, text, re.IGNORECASE)
            matches.extend(found)

        return matches
