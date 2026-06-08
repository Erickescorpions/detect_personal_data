from .keyword_detector import KeywordDetector
from app.domain.parsing.tokens import INVENTORY_KEYWORDS


class InventoryKeywordDetector(
    KeywordDetector
):

    def __init__(self):

        super().__init__(
            INVENTORY_KEYWORDS
        )