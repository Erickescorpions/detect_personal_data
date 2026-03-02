from app.domain.models.ig_observation import ObservationResult
from app.domain.models.ig_parsing import SupportMatch
from app.domain.validators.date_validator import has_valid_date
from app.shared.string_utils import normalize
from app.domain.detectors.specific_location_detector import SpecificLocationDetector
import re
from datetime import datetime


def indicate_type_support(value: str, supports: list[SupportMatch]) -> list[str]:
    """
    Devuelve lista de soportes faltantes.
    Si la lista está vacía, todo está correcto.
    """
    missing = []

    has_digital = (
        'DIGITAL' in value or
        'ELECTRONICO' in value
    )
    has_fisico = 'FISICO' in value
    has_hibrido = 'HIBRIDO' in value

    for support in supports:

        if support.category == 'DIGITAL':
            if not (has_digital or has_hibrido):
                missing.append('FALTA COLOCAR: SOPORTE DIGITAL')

        elif support.category == 'FISICO':
            if not (has_fisico or has_hibrido):
                missing.append('FALTA COLOCAR: SOPORTE FISICO')

        else:
            missing.append('SOPORTE DESCONOCIDO, NO SE PUEDE VERIFICAR')

    return missing


def review_size_record(value: str, supports: list[SupportMatch]) -> list[str]:
    """
    Devuelve lista de especificaciones de tamaño faltantes.
    """
    missing = []
    DIGITAL_PATTERN = re.compile(r'\b\d+\s*(KB|MB)\b', re.IGNORECASE)
    FISICO_PATTERN = re.compile(
        r'\b\d+\s*(FOJA(S)?|HOJA(S)?)\b', re.IGNORECASE
    )

    for support in supports:
        if support.category == 'DIGITAL':
            if not DIGITAL_PATTERN.search(value):
                missing.append('FALTA ESPECIFICAR TAMAÑO EN KB O MB')

        elif support.category == 'FISICO':
            if not FISICO_PATTERN.search(value):
                missing.append('FALTA ESPECIFICAR FOJAS')

        else:
            missing.append(f'CATEGORIA NO SOPORTADA ({support.category})')

    return missing


def protect_size_specification(value: str) -> str:
    """
    Protege el tamaño especificado en las observaciones,
    evitando que se considere una violación.
    """
    pattern = r'\b\d+\s*(KB|MB|FOJA(S)?|HOJA(S)?)\b'
    protected_value = re.sub(pattern, '_TAM_EXPEDIENTE_',
                             value, flags=re.IGNORECASE)
    return protected_value


def observations_review(observation_text: str, date_end: datetime | None, supports: list[SupportMatch]):
    missing_supports = indicate_type_support(observation_text, supports)

    if has_valid_date(date_end):
        missing_sizes = review_size_record(observation_text, supports)
    else:
        missing_sizes = []

    observation_protected = protect_size_specification(observation_text)
    sld = SpecificLocationDetector()
    violation = sld.check(observation_protected)
    has_specific_location = violation is not None

    return ObservationResult(
        has_support_type=len(missing_supports) == 0,
        has_size_specification=len(missing_sizes) == 0,
        has_specific_location=has_specific_location,
        missing_supports=missing_supports,
        missing_sizes=missing_sizes
    )
