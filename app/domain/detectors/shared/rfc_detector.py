from app.domain.detectors.shared.regex_detector import RegexDetector
from app.domain.detectors.shared.compiled_patterns import RFC_PATTERN


class RFCDetector(RegexDetector):

    def __init__(self):
        super().__init__(RFC_PATTERN)