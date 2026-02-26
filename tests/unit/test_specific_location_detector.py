from app.domain.detectors.specific_location_detector import SpecificLocationDetector, Violation

def test_detect_specific_location():
    detector = SpecificLocationDetector()
    support = {
        "canonical": "REPISA",
        "category": "FISICO",
        "raw": "SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095"
    }
    result = detector.check_support(support)
    assert result == Violation.UBICACION_ESPECIFICA

def test_detect_specific_location_digital():
    detector = SpecificLocationDetector()
    support = {
        "canonical": "EQUIPO DE COMPUTO",
        "category": "DIGITAL",
        "raw": "COMPUTADORA DELL SIN NÚMERO DE SERIE"
    }
    result = detector.check_support(support)
    assert result == Violation.UBICACION_ESPECIFICA

def test_detect_specific_location_cloud():
    detector = SpecificLocationDetector()
    support = {
        "canonical": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "category": "DIGITAL",
        "raw": "EN DRIVE EN https://drive.google.com/drive/folders/1234567890"
    }

    result = detector.check_support(support)
    assert result == Violation.UBICACION_ESPECIFICA
