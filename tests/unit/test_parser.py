from app.domain.ig.parsing.parser import Parser


def test_parse_valid_area_and_supports():
    """
    GIVEN a valid text with area and supports
    THEN expected to return an object with the detected area and supports
    """
    test = "AREA DE PRUEBA, SERVIDOR, MUEBLE"
    catalogo_areas = ["AREA DE PRUEBA", "Area de Test"]

    parser = Parser()
    result = parser.parse(test, catalogo_areas)

    assert result.area == "AREA DE PRUEBA"
    assert len(result.supports) == 2
    assert len(result.tokens) == 2
    assert result.supports[0].raw == "SERVIDOR"
    assert result.supports[1].raw == "MUEBLE"


def test_parse_detect_area_and_supports_and_return_tokens_with_info():
    """
    GIVEN a valid text with area and supports
    THEN expected to return an object with the detected area and supports
    """
    test = "AREA DE PRUEBA, SERVIDOR ROJO CON BLANCO, MUEBLE CAFE CON NEGRO EN SEGUNDO PISO"
    catalogo_areas = ["AREA DE PRUEBA", "Area de Test"]

    parser = Parser()
    result = parser.parse(test, catalogo_areas)

    assert result.area == "AREA DE PRUEBA"
    assert len(result.supports) == 2
    assert result.tokens[0] == "SERVIDOR ROJO CON BLANCO"
    assert result.tokens[1] == "MUEBLE CAFE CON NEGRO EN SEGUNDO PISO"


def test_parse_error_should_have_area_at_the_begin():
    """
    GIVEN a text without area at the beginning
    THEN expected to raise a ValueError
    """
    test = "SERVIDOR ROJO CON BLANCO, MUEBLE CAFE CON NEGRO EN SEGUNDO PISO, AREA DE PRUEBA"
    catalogo_areas = ["AREA DE PRUEBA", "Area de Test"]

    parser = Parser()
    result = parser.parse(test, catalogo_areas)

    assert result.errors == ["El área productora debe aparecer antes que los soportes"]
