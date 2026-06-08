from app.domain.detectors.shared.regex_detector import RegexDetector
from app.domain.detectors.shared.compiled_patterns import EMAIL_PATTERN


class EmailDetector(RegexDetector):

    def __init__(self):
        super().__init__(EMAIL_PATTERN)