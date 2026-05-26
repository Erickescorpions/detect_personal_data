from app.domain.detectors.shared.regex_detector import RegexDetector
from app.domain.detectors.shared.compiled_patterns import PHONE_PATTERN


class PhoneDetector(RegexDetector):

    def __init__(self):
        super().__init__(PHONE_PATTERN)