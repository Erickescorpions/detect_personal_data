from app.domain.detectors.location.specific_location_detector import (
    SpecificLocationDetector,
)
from app.domain.models.detection_result import DetectionResult
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.messages.messages import MISSING_AREA, MISSING_LOCATION, MISSING_SUPPORTS


class LocationReviewService:

    def __init__(self):
        self.detector = SpecificLocationDetector()

    def review(self, ubication_value, parse_result):

        if not ubication_value or ubication_value.strip() == "":
            return [
                DetectionResult(
                    type=FindingType.UBICACION_INCOMPLETA,
                    severity=Severity.HIGH,
                    matches=[],
                    message=MISSING_LOCATION,
                )
            ]

        missing_area = parse_result.area is None
        missing_supports = not parse_result.supports
        detections = []

        if missing_area:
            detections.append(
                DetectionResult(
                    type=FindingType.UBICACION_INCOMPLETA,
                    severity=Severity.MEDIUM,
                    matches=[],
                    message=MISSING_AREA,
                )
            )

        if missing_supports:
            detections.append(
                DetectionResult(
                    type=FindingType.UBICACION_INCOMPLETA,
                    severity=Severity.HIGH,
                    matches=[],
                    message=MISSING_SUPPORTS,
                )
            )

        for token in parse_result.tokens:
            detections.extend(self.detector.check(token))

        return detections
