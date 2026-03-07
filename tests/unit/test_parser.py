from app.domain.parsing.Parser import Parser
from sentence_transformers import SentenceTransformer, util


def normalize_supports(supports):
    return {
        (s["canonical"], s["category"], s["raw"])
        for s in supports
    }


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

    expected = {
        'area': 'DEPARTAMENTO DE INFORMATICA',
        'supports': [
            {
                "canonical": "SERVIDOR",
                "category": "DIGITAL",
                "raw": "SERVIDOR CENTRAL"
            },
            {
                "canonical": "ARCHIVERO",
                "category": "FISICO",
                "raw": "ARCHIVERO PRINCIPAL"
            }
        ]
    }

    assert expected['area'] == result['area']
    assert normalize_supports(
        expected["supports"]) == normalize_supports(result["supports"])


def test_parse_large_description_location():
    parser = Parser()
    raw_text = "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE INFORMATICA']
    result = parser.parse(raw_text, areas_catalog)
    print(result)

    expected = {
        'area': 'SECRETARIA GENERAL',
        'supports': [
            {
                "canonical": "REPISA",
                "category": "FISICO",
                "raw": "REPISA CON NÚMERO DE RESGUARDO 02425095",
            },
            {
                "canonical": "EQUIPO DE COMPUTO",
                "category": "DIGITAL",
                "raw": "COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM"
            },
        ],
        'analysis_fragments': [
            'AREA SECRETARIAL',
            'EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN'
        ]

    }

    assert expected['area'] == result['area']
    assert normalize_supports(
        expected["supports"]) == normalize_supports(result["supports"])


def test_parse_cloud_location():
    parser = Parser()
    raw_text = "EN DRIVE EN https://drive.google.com/drive/folders/1234567890"
    result = parser.parse(raw_text)

    expected = {
        'area': None,
        'supports': [
            {
                "canonical": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
                "category": "DIGITAL",
                "raw": "DRIVE EN https://drive.google.com/drive/folders/1234567890"
            }
        ]
    }

    assert expected['area'] == result['area']
    assert normalize_supports(
        expected["supports"]) == normalize_supports(result["supports"])

# DEPARTAMENTO DE PLANEACION Y EVALUACIÓN. COMPUTADORA.


def test_parse_dot_separation():
    parser = Parser()
    raw_text = "DEPARTAMENTO DE PLANEACION Y EVALUACIÓN. COMPUTADORA."
    areas_catalog = ['SECRETARIA GENERAL', 'DEPARTAMENTO DE PLANEACION Y EVALUACIÓN']
    result = parser.parse(raw_text, areas_catalog)

    expected = {
        'area': 'DEPARTAMENTO DE PLANEACION Y EVALUACIÓN',
        'supports': [
            {
                "canonical": "EQUIPO DE COMPUTO",
                "category": "DIGITAL",
                "raw": "COMPUTADORA"
            }
        ]
    }

    print(result)

    assert expected['area'] == result['area']
    assert normalize_supports(expected["supports"]) == normalize_supports(result["supports"])
