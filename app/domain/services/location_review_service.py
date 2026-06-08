from dataclasses import dataclass
from app.domain.detectors.location.specific_location_detector import (
    SpecificLocationDetector,
)


import logging

logger = logging.getLogger(__name__)


class LocationReviewService:

    DETECTION_CONFIG = {
        "computer_names": {
            "message": ("Se detectaron posibles marcas o nombres de equipos.")
        },
        "cloud_paths": {
            "message": ("Se detectaron posibles rutas locales o servicios en la nube.")
        },
        "institutional_systems": {
            "message": ("Se detectaron posibles sistemas institucionales.")
        },
        "furniture": {
            "message": (
                "Se detectó una posible referencia específica de ubicación física:"
            )
        },
        "spatial": {"message": ("Se detectaron posibles referencias espaciales.")},
        "inventory": {
            "message": ("Se detectaron posibles números de inventario o serie.")
        },
    }

    def __init__(self):
        self.detector = SpecificLocationDetector()

    def review(self, parse_result):

        missing_area = parse_result.area is None
        missing_support = not parse_result.supports

        detections = []

        if not missing_support:
            for token in parse_result.tokens:
                token_detections = self.detector.check(token)
                detections.extend(token_detections)

        formatted_detections = []

        for detection in detections:

            if not detection.matches:
                continue

            config = self.DETECTION_CONFIG.get(detection.type, {})

            unique_values = sorted(set(detection.matches))

            formatted_detections.append(
                {
                    "type": detection.type,
                    "severity": detection.severity.value,
                    "message": config.get("message", detection.type),
                    "matches": unique_values,
                }
            )

        return {
            "has_location_issues": (
                missing_area
                or missing_support
                or len(formatted_detections) > 0
                or len(parse_result.analysis_fragments) > 0
            ),
            "missing_area": missing_area,
            "missing_support": missing_support,
            "analysis_fragments": parse_result.analysis_fragments,
            "detections": formatted_detections,
        }
