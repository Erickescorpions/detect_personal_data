from app.domain.parsing.Parser import Parser
from app.domain.models.ig_parsing import ParseResult, SupportMatch


def simplify_supports(supports):
    return [(s.canonical, s.category) for s in supports]


def test_parse():
    """
    GIVEN a text with specific location from IG
    WHEN the location format is detected:
        NOMBRE DEL AREA PRODUCTORA,
        SOPORTE PERMITIDO 1,
        SOPORTE PERMITIDO 2
    THEN expected to have specific tokens
    """
    parser = Parser()
    raw_text = "DEPARTAMENTO DE INFORMATICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL"
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    result = parser.parse(raw_text, areas_catalog)

    expected = ParseResult(
        area="DEPARTAMENTO DE INFORMATICA",
        supports=[
            SupportMatch(canonical="SERVIDOR", category="DIGITAL",
                         raw="SERVIDOR CENTRAL"),
            SupportMatch(canonical="ARCHIVERO", category="FISICO",
                         raw="ARCHIVERO PRINCIPAL")
        ],
        analysis_fragments="",
        text_without_area="SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL"
    )

    assert result.area == expected.area

    assert simplify_supports(result.supports) == [
        ("SERVIDOR", "DIGITAL"),
        ("ARCHIVERO", "FISICO")
    ]


def test_parse_large_description_location():
    parser = Parser()
    raw_text = "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    result = parser.parse(raw_text, areas_catalog)
    print(result)

    expected = ParseResult(
        area="SECRETARIA GENERAL",
        supports=[
            SupportMatch(canonical="REPISA", category="FISICO",
                         raw="REPISA CON NÚMERO DE RESGUARDO 02425095"),
            SupportMatch(canonical="EQUIPO DE COMPUTO", category="DIGITAL",
                         raw="COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM")
        ],
        analysis_fragments=[
            'AREA SECRETARIAL',
            'EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN'
        ],
        text_without_area="EN LA  , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
    )

    assert result.area == expected.area
    assert simplify_supports(result.supports) == [
        ("REPISA", "FISICO"),
        ("EQUIPO DE COMPUTO", "DIGITAL")
    ]

def test_parse_cloud_location():
    parser = Parser()
    raw_text = "EN DRIVE EN https://drive.google.com/drive/folders/1234567890"
    result = parser.parse(raw_text)

    assert result.area is None

    assert simplify_supports(result.supports) == [
        ("SERVICIO DE ALMACENAMIENTO EN LA NUBE", "DIGITAL")
    ]

def test_parse_dot_separation():
    parser = Parser()
    raw_text = "DEPARTAMENTO DE PLANEACION Y EVALUACIÓN. COMPUTADORA."
    areas_catalog = ['SECRETARIA GENERAL',
                     'DEPARTAMENTO DE PLANEACION Y EVALUACIÓN']

    result = parser.parse(raw_text, areas_catalog)

    assert result.area == 'DEPARTAMENTO DE PLANEACION Y EVALUACIÓN'

    assert simplify_supports(result.supports) == [
        ("EQUIPO DE COMPUTO", "DIGITAL")
    ]