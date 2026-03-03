class PersonalDataReviewService:

    DETECTION_MESSAGES = {
        "names": "Nombres detectados",
        "emails": "Correos detectados",
        "curp": "CURP detectado",
        "rfc": "RFC detectado",
        "phones": "Teléfonos detectados",
        "bank_accounts": "Posible cuenta bancaria detectada",
        "clabe": "CLABE detectada",
        "nss": "NSS detectado"
    }

    def __init__(self, detector):
        self.detector = detector

    def review(self, text: str):

        results = self.detector.detect_all(text)
        comments = []

        for key, values in results.items():
            if values:
                message = self.DETECTION_MESSAGES.get(key, key)
                unique_values = list(set(values))
                values_str = ", ".join(unique_values)
                comments.append(f"{message}: {values_str}")

        return {
            "detections": results,
            "comments": comments,
            "has_personal_data": bool(comments)
        }
