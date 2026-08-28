from app.domain.ig.parsing.codigo_clasificacion_parser import CodigoClasificacionParser
from app.domain.models.codigo_clasificacion import CodigoClasificacion


def test_if_codigo_clasificacion_valid_return_a_codigo_clasificacion_object():
    parser = CodigoClasificacionParser()
    result = parser.parse('UNAM:1S.19.1/551-0"2026"/1')
    assert isinstance(result, CodigoClasificacion)


def test_if_invalid_codigo_clasificacion_raise_value_error():
    parser = CodigoClasificacionParser()
    try:
        parser.parse('UNAM:1S.19.1/551-0"2026"')
    except ValueError as e:
        assert str(e) == "El código de clasificación no tiene el formato esperado."


def test_missing_year_in_codigo_clasificacion_raise_value_error():
    parser = CodigoClasificacionParser()
    try:
        parser.parse('UNAM:1S.19.1/551-0""/1')
    except ValueError as e:
        assert str(e) == "El área y año no tienen el formato esperado."
