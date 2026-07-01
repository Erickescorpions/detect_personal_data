from app.domain.detectors.location.specific_location_detector import (
    SpecificLocationDetector,
)
from app.domain.models.detection_result import Detections, DetectionResult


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

            if not detection.matches:
                continue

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

    def review(self, parse_result):

        missing_area = parse_result.area is None
        missing_support = not parse_result.supports

        detections = []

        if not missing_support:

            for token in parse_result.tokens:

                detections.extend(self.detector.check(token))

        formatted_detections = self._format_detections(detections)

        return {
            "has_location_issues": (
                missing_area
                or missing_support
                or bool(formatted_detections)
                or bool(parse_result.analysis_fragments)
            ),
            "missing_area": missing_area,
            "missing_support": missing_support,
            "analysis_fragments": parse_result.analysis_fragments,
            "detections": formatted_detections,
        }
