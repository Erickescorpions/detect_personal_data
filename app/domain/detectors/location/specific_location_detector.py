import re
from app.domain.models.Violations import Violation
from app.domain.models.detection_result import DetectionResult
from app.domain.models.severity import Severity
from app.domain.detectors.shared.path_detector import PathDetector
from app.domain.detectors.shared.computer_name_detector import ComputerNameDetector
from app.domain.detectors.shared.institutional_system_detector import (
    InstitutionalSystemDetector,
)
from app.domain.detectors.shared.physicalLocationReferenceDetector import (
    PhysicalLocationReferenceDetector,
)
from app.domain.detectors.shared.inventory_keyword_detectors import (
    InventoryKeywordDetector,
)


class SpecificLocationDetector:

    def __init__(self):
        self.computer_name_detector = ComputerNameDetector()  # siempre
        self.path_detector = PathDetector()  # siempre
        self.institutional_system_detector = InstitutionalSystemDetector()  # siempre
        self.inventory_detector = InventoryKeywordDetector()
        self.physical_location_reference_detector = PhysicalLocationReferenceDetector()

    # DETECCIONES

    def detect_inventory_context(self, text: str) -> list[str]:
        return self.inventory_detector.detect(text)

    def detect_computer_names(self, text: str) -> list[str]:
        return self.computer_name_detector.detect(text)

    def detect_cloud_or_paths(self, text: str) -> list[str]:
        return self.path_detector.detect(text)

    def detect_institutional_systems(self, text: str) -> list[str]:
        return self.institutional_system_detector.detect(text)

    def detect_physical_locations(self, text: str) -> list[str]:
        return self.physical_location_reference_detector.detect(text)

    # HELPERS

    def build_detection(
        self, dtype: str, severity: Severity, message: str, matches: list[str]
    ) -> DetectionResult:

        return DetectionResult(
            type=dtype, severity=severity, message=message, matches=matches
        )

    # VALIDACIONES DIGITALES

    def _check_digital_support(self, raw: str) -> list[DetectionResult]:

        detections = []

        # Marcas de computadoras/equipos

        computer_names = self.detect_computer_names(raw)

        if computer_names:

            detections.append(
                self.build_detection(
                    "computer_names",
                    Severity.MEDIUM,
                    ("Se encontraron posibles marcas de equipo o computadora."),
                    computer_names,
                )
            )

        # Rutas locales, URLs o servicios en la nube

        cloud_or_paths = self.detect_cloud_or_paths(raw)

        if cloud_or_paths:

            detections.append(
                self.build_detection(
                    "cloud_paths",
                    Severity.HIGH,
                    ("Se encontraron posibles rutas o servicios en la nube."),
                    cloud_or_paths,
                )
            )

        # Sistemas institucionales

        institutional_systems = self.detect_institutional_systems(raw)

        if institutional_systems:

            detections.append(
                self.build_detection(
                    "institutional_systems",
                    Severity.MEDIUM,
                    ("Se encontraron posibles sistemas institucionales."),
                    institutional_systems,
                )
            )

        return detections

    # VALIDACIONES FISICAS

    def _check_physical_support(self, raw: str) -> list[DetectionResult]:
        detections = []
        physical_matches = self.detect_physical_locations(raw)

        if physical_matches:

            detections.append(
                self.build_detection(
                    Violation.UBICACION_ESPECIFICA,
                    Severity.HIGH,
                    (
                        "Se encontraron posibles referencias físicas "
                        "específicas de localización."
                    ),
                    physical_matches,
                )
            )

        return detections

    # INVENTARIOS / SERIES

    def _check_inventory_context(self, raw: str) -> list[DetectionResult]:

        detections = []

        # Primero buscamos palabras clave:
        # INVENTARIO
        # SERIE
        # TAG
        # ACTIVO FIJO

        inventory_keywords = self.detect_inventory_context(raw)

        if not inventory_keywords:
            return detections

        # Solo si existe contexto relacionado con inventarios
        # buscamos números largos.

        possible_numbers = re.findall(r"\b\d{4,}\b", raw)

        matches = inventory_keywords + possible_numbers

        detections.append(
            self.build_detection(
                Violation.UBICACION_ESPECIFICA,
                Severity.HIGH,
                ("Se encontraron posibles referencias de inventario o serie."),
                matches,
            )
        )

        return detections

    def check(self, text: str) -> list[DetectionResult]:

        if not text or not text.strip():
            return []

        detections = []

        detections.extend(self._check_inventory_context(text))
        detections.extend(self._check_digital_support(text))
        detections.extend(self._check_physical_support(text))

        return detections
