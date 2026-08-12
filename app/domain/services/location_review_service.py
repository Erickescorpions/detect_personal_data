from app.domain.detectors.location.specific_location_detector import (
    SpecificLocationDetector,
)
from app.domain.models.detection_result import Detections, DetectionResult
from app.domain.models.severity import Severity


class LocationReviewService:

    DETECTION_CONFIG = {
        Detections.COMPUTER_NAME: {
            "message": ("Se detectaron posibles nombres o marcas de equipos de cómputo")
        },
        Detections.CLOUD_PATH: {
            "message": (
                "Se detectaron posibles rutas de acceso o servicios de almacenamiento"
            )
        },
        Detections.INSTITUTIONAL_SYSTEM: {
            "message": ("Se detectaron posibles nombres de sistemas institucionales")
        },
        Detections.PHYSICAL_LOCATION_REFERENCE: {
            "message": (
                "Se detectó una posible descripción que indica el lugar exacto donde se resguarda la documentación"
            )
        },
        Detections.INVENTORY_REFERENCE: {
            "message": (
                "Se detectaron posibles números de inventario, serie o identificación"
            )
        },
    }

    def __init__(self):
        self.detector = SpecificLocationDetector()

    def _format_detections(self, detections) -> list[DetectionResult]:

        formatted = []

        for detection in detections:
            config = self.DETECTION_CONFIG.get(detection.type, {})

            formatted.append(
                DetectionResult(
                    type=detection.type,
                    severity=detection.severity,
                    matches=sorted(set(detection.matches)),
                    message=config.get("message", str(detection.type)),
                )
            )

        return formatted

    def review(self, ubication_value, parse_result):

        if not ubication_value or ubication_value.strip() == "":
            return [
                DetectionResult(
                    type=Detections.SIN_SOPORTES_DOCUMENTALES,
                    severity=Severity.HIGH,
                    matches=[],
                    message="No se identificó un área responsable ni soportes documentales.",
                )
            ]

        missing_area = parse_result.area is None
        missing_supports = not parse_result.supports
        detections = []

        if missing_area:
            detections.append(
                DetectionResult(
                    type=Detections.AREA_PRODUCTORA_NO_CATALOGADA,
                    severity=Severity.MEDIUM,
                    matches=[],
                    message="No se identificó un área responsable.",
                )
            )

        if missing_supports:
            detections.append(
                DetectionResult(
                    type=Detections.SIN_SOPORTES_DOCUMENTALES,
                    severity=Severity.HIGH,
                    matches=[],
                    message="No se identificó el tipo de resguardo de la documentación.",
                )
            )

        detector_detections = []

        for token in parse_result.tokens:
            detector_detections = self.detector.check(token)

        formatted_detections = self._format_detections(detector_detections)

        detections.extend(formatted_detections)

        return detections
