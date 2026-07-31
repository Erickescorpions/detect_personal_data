from app.domain.parsing.Parser import Parser


def test_parse():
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


def test_parse_invalid():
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
