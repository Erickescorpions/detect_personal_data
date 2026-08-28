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

    def review(self, value):

        if not value or value.strip() == "":
            return [
                DetectionResult(
                    type=FindingType.UBICACION_INCOMPLETA,
                    severity=Severity.MEDIUM,
                    matches=[],
                    message=MISSING_LOCATION,
                )
            ]

        detections = self.detector.check(value)

        return detections
