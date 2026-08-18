from app.domain.detectors.location.specific_location_detector import (
    SpecificLocationDetector,
)
from app.domain.models.detection_result import DetectionResult
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity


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
                    message=(
                        "La ubicación está vacía. Registre el <strong>área productora</strong> "
                        "y el <strong>tipo de mueble o espacio</strong> donde se resguarda la documentación."
                    ),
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
                    message=(
                        "No se identificó el área productora. La ubicación debe indicar el "
                        "<strong>área productora</strong> seguida del <strong>tipo de mueble</strong> "
                        "(por ejemplo, archivero) o del <strong>tipo de espacio</strong> donde se "
                        "encuentra la documentación."
                    ),
                )
            )

        if missing_supports:
            detections.append(
                DetectionResult(
                    type=FindingType.UBICACION_INCOMPLETA,
                    severity=Severity.HIGH,
                    matches=[],
                    message=(
                        "Falta indicar dónde se resguarda la documentación. Agregue el "
                        "<strong>tipo de mueble</strong> (por ejemplo, archivero) o el "
                        "<strong>tipo de espacio</strong> donde se encuentra."
                    ),
                )
            )

        for token in parse_result.tokens:
            detections.extend(self.detector.check(token))

        return detections
