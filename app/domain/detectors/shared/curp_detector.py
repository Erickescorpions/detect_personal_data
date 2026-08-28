from app.domain.detectors.shared.regex_detector import RegexDetector
from app.domain.detectors.shared.compiled_patterns import CURP_PATTERN


class CurpDetector(RegexDetector):

    def __init__(self):
        super().__init__(CURP_PATTERN)