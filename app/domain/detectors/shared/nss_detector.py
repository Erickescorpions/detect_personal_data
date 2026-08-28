from app.domain.detectors.shared.regex_detector import RegexDetector
from app.domain.detectors.shared.compiled_patterns import NSS_PATTERN


class NSSDetector(RegexDetector):

    def __init__(self):
        super().__init__(NSS_PATTERN)