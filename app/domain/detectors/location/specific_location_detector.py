import re
from app.domain.models.detection_result import DetectionResult
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.domain.detectors.shared.path_detector import PathDetector
from app.domain.detectors.shared.computer_name_detector import ComputerNameDetector
from app.domain.detectors.shared.institutional_system_detector import (
    InstitutionalSystemDetector,
)
from app.domain.detectors.shared.physical_location_reference_detector import (
    PhysicalLocationReferenceDetector,
)
from app.domain.detectors.shared.inventory_keyword_detectors import (
    InventoryKeywordDetector,
)
from app.messages.messages import (
    CLOUD_OR_PATHS_DETECTION,
    COMPUTER_NAMES_DETECTION,
    IDENTIFICATION_NUMBER_DETECTION,
    INSTITUTIONAL_SYSTEMS_DETECTION,
    PHYSICAL_LOCATION_REFERENCE_DETECTION,
)


class SpecificLocationDetector:

    def __init__(self):
        self.computer_name_detector = ComputerNameDetector()
        self.path_detector = PathDetector()
        self.institutional_system_detector = InstitutionalSystemDetector()
        self.inventory_detector = InventoryKeywordDetector()
        self.physical_location_reference_detector = PhysicalLocationReferenceDetector()

    def _check_digital_locations(self, raw: str) -> list[DetectionResult]:
        detections = []

        computer_names = self.computer_name_detector.detect(raw)

        if computer_names:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_RESERVADA,
                    severity=Severity.MEDIUM,
                    matches=computer_names,
                    message=COMPUTER_NAMES_DETECTION,
                )
            )

        cloud_or_paths = self.path_detector.detect(raw)

        if cloud_or_paths:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_RESERVADA,
                    severity=Severity.HIGH,
                    matches=cloud_or_paths,
                    message=CLOUD_OR_PATHS_DETECTION,
                )
            )

        institutional_systems = self.institutional_system_detector.detect(raw)

        if institutional_systems:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_RESERVADA,
                    severity=Severity.MEDIUM,
                    matches=institutional_systems,
                    message=INSTITUTIONAL_SYSTEMS_DETECTION,
                )
            )

        return detections

    def _check_physical_locations(self, raw: str) -> list[DetectionResult]:
        detections = []

        physical_matches = self.physical_location_reference_detector.detect(raw)

        if physical_matches:

            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_RESERVADA,
                    severity=Severity.HIGH,
                    matches=physical_matches,
                    message=PHYSICAL_LOCATION_REFERENCE_DETECTION,
                )
            )

        return detections

    def _check_inventory_context(self, raw: str) -> list[DetectionResult]:
        detections = []

        inventory_keywords = self.inventory_detector.detect(raw)

        if not inventory_keywords:
            return detections

        possible_numbers = re.findall(r"\b\d{4,}\b", raw)

        matches = inventory_keywords + possible_numbers

        detections.append(
            DetectionResult(
                type=FindingType.INFORMACION_RESERVADA,
                severity=Severity.HIGH,
                matches=matches,
                message=IDENTIFICATION_NUMBER_DETECTION,
            )
        )

        return detections

    def check(self, text: str) -> list[DetectionResult]:
        if not text or not text.strip():
            return []

        detections = []

        detections.extend(self._check_inventory_context(text))
        detections.extend(self._check_digital_locations(text))
        detections.extend(self._check_physical_locations(text))

        return detections
