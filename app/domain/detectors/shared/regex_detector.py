import re


class RegexDetector:

    def __init__(self, pattern: str, flags=0):
        self.regex = re.compile(pattern, flags)

    def detect(self, text: str) -> list[str]:
        if not text:
            return []

        return self.regex.findall(text)