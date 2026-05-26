from dataclasses import dataclass
from app.domain.detectors.specific_location_detector import SpecificLocationDetector
from app.domain.suggestion_message import (
    build_suggestion_message_no_support,
    build_suggestion_message_specific_location
)
from app.domain.models.ig_parsing import ParseResult

@dataclass
class LocationResult:
    has_violation: bool
    suggestion_message: str | None = None


class LocationReviewService:

    def __init__(self):
        self.detector = SpecificLocationDetector()

    def review(self, parse_result: ParseResult):

        missing_area = parse_result.area is None
        missing_support = not parse_result.supports

        violations_in_text = []

        if not missing_support:
            violations_in_text = self.detector.check(
                parse_result.text_without_area
            )

        has_violation = (
            missing_area
            or missing_support
            or bool(violations_in_text)
            or len(parse_result.analysis_fragments) > 0
        )

        if not has_violation:
            return LocationResult(False)

        if missing_support:
            message = build_suggestion_message_no_support(
                parse_result.area,
                violations_in_text
            )
        else:
            message = build_suggestion_message_specific_location(
                parse_result.area,
                parse_result.supports,
                violations_in_text
            )

        return LocationResult(True, message)