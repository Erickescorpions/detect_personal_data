class PersonalDataReviewService:
    DETECTION_CONFIG = {
        "names": {
            "message": (
                "Se detectaron posibles nombres de personas."
            )
        },

        "emails": {
            "message": (
                "Se detectaron direcciones de correo electrónico."
            )
        },

        "curp": {
            "message": (
                "Se detectó una CURP."
            )
        },

        "rfc": {
            "message": (
                "Se detectó un RFC."
            )
        },

        "systems": {
            "message": (
                "Se detectó una posible referencia a sistema institucional."
            )
        },

        "cloud": {
            "message": (
                "Se detectó una posible ruta o servicio en la nube."
            )
        }
    }

    def __init__(self, detector):
        self.detector = detector


    def review(self, text: str):
        detections = self.detector.detect_all(text)

        formatted_detections = []

        for detection in detections:

            if not detection.matches:
                continue

            config = self.DETECTION_CONFIG.get(
                detection.type,
                {}
            )

            unique_values = sorted(
                set(detection.matches)
            )

            formatted_detections.append({
                "type": detection.type,
                "severity": detection.severity.value,
                "message": config.get(
                    "message",
                    detection.type
                ),
                "matches": unique_values
            })

        return {
            "detections": formatted_detections,
            "has_personal_data": bool(formatted_detections)
        }
