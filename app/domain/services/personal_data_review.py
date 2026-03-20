class PersonalDataReviewService:

    DETECTION_MESSAGES = {
        "names": "Se detectaron nombres de personas. Evita incluir datos personales en el expediente si no son estrictamente necesarios o están debidamente justificados.",
        "emails": "Se detectaron direcciones de correo electrónico. Verifica si su inclusión es necesaria o si deben anonimizarse.",
        "curp": "Se detectó una CURP. Este es un dato personal sensible; revisa si debe suprimirse o protegerse.",
        "rfc": "Se detectó un RFC. Confirma que su inclusión esté permitida y debidamente justificada.",
        "phones": "Se detectaron números telefónicos. Evalúa si deben eliminarse o anonimizarse.",
        "bank_accounts": "Se detectó un posible número de cuenta bancaria. Este es un dato financiero sensible y no debería incluirse en el instrumento.",
        "clabe": "Se detectó una CLABE interbancaria. Es un dato financiero sensible y debe eliminarse o protegerse.",
        "nss": "Se detectó un Número de Seguridad Social (NSS). Este es un dato personal sensible y debe suprimirse.",
        "systems": "Se detectó la posible referencia a un sistema institucional.",
        "cloud": "Se detectó una ruta o enlace a una plataforma en la nube. No se recomienda incluir rutas, enlaces directos o ubicaciones que expongan información sensible o accesos a sistemas."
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
