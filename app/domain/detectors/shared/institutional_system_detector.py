from app.domain.detectors.shared.keyword_detector import KeywordDetector
from app.domain.ig.parsing.tokens import INSTITUTIONAL_SYSTEMS


class InstitutionalSystemDetector(KeywordDetector):

    def __init__(self):
        super().__init__(INSTITUTIONAL_SYSTEMS)
