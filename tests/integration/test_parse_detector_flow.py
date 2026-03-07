from app.domain.parsing.Parser import Parser
from app.domain.detectors.specific_location_detector import SpecificLocationDetector, Violation


def test_parse_and_detect_violations_with_specific_location():
    """
    GIVEN a text with specific location information
    WHEN parsing the text and checking for violations
    THEN violations should be detected for supports with specific location details
    """
    parser = Parser()
    detector = SpecificLocationDetector()
    
    raw_text = "DEPARTAMENTO DE INFORMATICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL CON NÚMERO 12345"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    
    # Parse the text
    parsed_result = parser.parse(raw_text, areas_catalog)
    
    # Verify parsing results
    assert parsed_result['area'] == 'DEPARTAMENTO DE INFORMATICA'
    assert len(parsed_result['supports']) == 2
    
    # Check violations for each support
    violations = []
    for support in parsed_result['supports']:
        violation = detector.check_support(support)
        if violation:
            violations.append({
                'support': support,
                'violation': violation
            })
    
    # Should detect violation for ARCHIVERO with number
    assert len(violations) > 0
    assert any(v['violation'] == Violation.UBICACION_ESPECIFICA for v in violations)


def test_parse_and_detect_violations_digital_with_computer_brand():
    """
    GIVEN a text with digital support containing computer brand
    WHEN parsing and checking for violations
    THEN should detect UBICACION_ESPECIFICA violation
    """
    parser = Parser()
    detector = SpecificLocationDetector()
    
    raw_text = "EN LA SECRETARIA GENERAL, COMPUTADORA DELL SIN NÚMERO DE SERIE"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    
    # Parse the text
    parsed_result = parser.parse(raw_text, areas_catalog)
    
    # Verify parsing results
    assert parsed_result['area'] == 'SECRETARIA GENERAL'
    assert len(parsed_result['supports']) > 0
    
    # Find the digital support
    digital_support = next(
        (s for s in parsed_result['supports'] if s['category'] == 'DIGITAL'),
        None
    )
    
    assert digital_support is not None
    
    # Check violation
    violation = detector.check_support(digital_support)
    assert violation == Violation.UBICACION_ESPECIFICA


def test_parse_and_detect_violations_physical_with_spatial_location():
    """
    GIVEN a text with physical support containing spatial indicators
    WHEN parsing and checking for violations
    THEN should detect UBICACION_ESPECIFICA violation
    """
    parser = Parser()
    detector = SpecificLocationDetector()
    
    raw_text = "SECRETARIA GENERAL, ARCHIVERO METALICO EN EL PISO 3"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    
    # Parse the text
    parsed_result = parser.parse(raw_text, areas_catalog)
    
    # Verify parsing results
    assert parsed_result['area'] == 'SECRETARIA GENERAL'
    assert len(parsed_result['supports']) > 0
    
    # Find the physical support
    physical_support = next(
        (s for s in parsed_result['supports'] if s['category'] == 'FISICO'),
        None
    )
    
    assert physical_support is not None
    
    # Check violation
    violation = detector.check_support(physical_support)
    assert violation == Violation.UBICACION_ESPECIFICA


def test_parse_and_detect_violations_digital_with_email():
    """
    GIVEN a text with digital support containing email
    WHEN parsing and checking for violations
    THEN should detect DATOS_PERSONALES violation
    """
    parser = Parser()
    detector = SpecificLocationDetector()
    
    raw_text = "DEPARTAMENTO DE INFORMATICA, CORREO ELECTRONICO usuario@example.com"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    
    # Parse the text
    parsed_result = parser.parse(raw_text, areas_catalog)
    
    # Verify parsing results
    assert parsed_result['area'] == 'DEPARTAMENTO DE INFORMATICA'
    assert len(parsed_result['supports']) > 0
    
    # Find the digital support
    digital_support = next(
        (s for s in parsed_result['supports'] if s['category'] == 'DIGITAL'),
        None
    )
    
    assert digital_support is not None
    
    # Check violation
    violation = detector.check_support(digital_support)
    assert violation == Violation.DATOS_PERSONALES


def test_parse_and_detect_no_violations():
    """
    GIVEN a text with supports without specific location details
    WHEN parsing and checking for violations
    THEN no violations should be detected
    """
    parser = Parser()
    detector = SpecificLocationDetector()
    
    raw_text = "SECRETARIA GENERAL, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    
    # Parse the text
    parsed_result = parser.parse(raw_text, areas_catalog)
    
    # Verify parsing results
    assert parsed_result['area'] == 'SECRETARIA GENERAL'
    assert len(parsed_result['supports']) == 2
    
    # Check violations for each support
    violations = []
    for support in parsed_result['supports']:
        violation = detector.check_support(support)
        if violation:
            violations.append(violation)
    
    # Should not detect violations for generic supports
    assert len(violations) == 0


def test_parse_and_detect_multiple_violations():
    """
    GIVEN a text with multiple supports containing violations
    WHEN parsing and checking for violations
    THEN multiple violations should be detected
    """
    parser = Parser()
    detector = SpecificLocationDetector()
    
    raw_text = "EN LA SECRETARIA GENERAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA EN COMPUTADORA DELL SIN NÚMERO DE SERIE"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    
    # Parse the text
    parsed_result = parser.parse(raw_text, areas_catalog)

    # Verify parsing results
    assert parsed_result['area'] == 'SECRETARIA GENERAL'
    assert len(parsed_result['supports']) >= 2
    


    # Check violations for each support
    violations = []
    for support in parsed_result['supports']:
        violation = detector.check_support(support)
        if violation:
            violations.append({
                'support': support['canonical'],
                'violation': violation
            })
    
    # Should detect multiple violations
    assert len(violations) >= 2
    assert all(v['violation'] == Violation.UBICACION_ESPECIFICA for v in violations)
