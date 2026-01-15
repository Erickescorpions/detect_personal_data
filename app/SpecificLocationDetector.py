import re
from .tokens import SupportType, PC_BRANDS


class Violation:
    UBICACION_ESPECIFICA = "UBICACION_ESPECIFICA"
    IDENTIFICADOR_INTERNO = "IDENTIFICADOR_INTERNO"
    EQUIPO_ESPECIFICO = "EQUIPO_ESPECIFICO"
    DATOS_PERSONALES = "DATOS_PERSONALES"


class SpecificLocationDetector:

    def detect_numbers(self, text: str) -> bool:
        return bool(re.search(r'\b\d+\b', text))

    def detect_emails(self, text: str) -> bool:
        patron = r'(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}'
        return bool(re.search(patron, text))

    def detect_computer_names(self, text: str) -> bool:
        upper = text.upper()
        return any(brand in upper for brand in PC_BRANDS)

    def check_text(self, tokens: dict):
        violations = set()
        details = {}

        for support, text in tokens.items():
            support_violations = []
            support_type = SupportType.type(support)

            if self.detect_numbers(text):
                violations.add(Violation.IDENTIFICADOR_INTERNO)
                support_violations.append({
                    "type": Violation.IDENTIFICADOR_INTERNO,
                    "reason": "Se detectó un número identificador",
                    "suggestion": "Eliminar números de inventario o resguardo",
                    "match": re.findall(r'\b\d+\b', text)
                })

            if self.detect_emails(text):
                violations.add(Violation.DATOS_PERSONALES)
                support_violations.append({
                    "type": Violation.DATOS_PERSONALES,
                    "reason": "Se detectó un correo electrónico",
                    "suggestion": "Eliminar datos personales",
                    "match": re.findall(r'@[A-Za-z0-9.-]+', text)
                })

            if support_type == "DIGITAL" and self.detect_computer_names(text):
                violations.add(Violation.EQUIPO_ESPECIFICO)
                support_violations.append({
                    "type": Violation.EQUIPO_ESPECIFICO,
                    "reason": "Se detectó marca de equipo de cómputo",
                    "suggestion": "Usar denominación genérica",
                    "match": [b for b in PC_BRANDS if b in text.upper()]
                })

            if support_violations:
                details[support] = support_violations

        return {
            "violations": list(violations),
            "details": details
        }



def test_detector_identifica_violaciones():
    tokens = {
        "REPISA": "REPISA CON NUMERO DE RESGUARDO 02425095",
        "COMPUTADORA": "COMPUTADORA DELL SIN NUMERO DE SERIE"
    }

    detector = SpecificLocationDetector()
    result = detector.check_text(tokens)
    print(result)

    assert Violation.IDENTIFICADOR_INTERNO in result["violations"]
    assert Violation.EQUIPO_ESPECIFICO in result["violations"]


if __name__ == "__main__":
    test_detector_identifica_violaciones()
    tokens = {
        'SERVIDOR': 'SERVIDOR CENTRAL', 'ARCHIVERO': 'ARCHIVERO PRINCIPAL'}
    detector = SpecificLocationDetector()
    result = detector.check_text(tokens)
    print(result)
