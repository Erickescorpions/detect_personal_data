from app.domain.models.detection_result import DetectionResult


class PersonalDataReviewService:

    DETECTION_CONFIG = {
        "names": {"message": ("Se detectaron posibles nombres de personas.")},
        "emails": {"message": ("Se detectaron direcciones de correo electrónico.")},
        "curp": {"message": ("Se detectó una CURP.")},
        "rfc": {"message": ("Se detectó un RFC.")},
        "systems": {
            "message": ("Se detectó una posible referencia a sistema institucional.")
        },
        "cloud": {"message": ("Se detectó una posible ruta o servicio en la nube.")},
    }

    def __init__(self, detector):
        self.detector = detector

    def _format_detections(
        self, detections: list[DetectionResult]
    ) -> list[DetectionResult]:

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

    def review(self, text: str):

        detections = self.detector.detect_all(text)

        formatted_detections = self._format_detections(detections)

        return {
            "detections": formatted_detections,
            "has_personal_data": bool(formatted_detections),
        }
