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
                missing.append(
                    "Debe especificar el tipo de soporte, en su caso corresponde: SOPORTE DIGITAL"
                )

        elif support.category == 'FISICO':
            if not (has_fisico or has_hibrido):
                missing.append(
                    "Debe especificar el tipo de soporte, en su caso corresponde: SOPORTE FISICO"
                )

        else:
            missing.append(
                "No se identificó un tipo de soporte válido. Debe indicarse en la columna \"UBICACIÓN\" el soporte en el que se resguarda el expediente (por ejemplo: SOPORTE FÍSICO, SOPORTE DIGITAL o SOPORTE HÍBRIDO)."
            )

    return missing


def review_size_record(value: str, supports: list[SupportMatch]) -> list[str]:
    """
    Devuelve lista de especificaciones de tamaño faltantes.
    """
    missing = []
    DIGITAL_PATTERN = re.compile(r'\b\d+\s*(KB|MB)\b')
    FISICO_PATTERN = re.compile(
        r'\b(\d+\s*(FOJAS?|HOJAS?)|(FOJAS?|HOJAS?)\s*\d+)\b'
    )

    for support in supports:
        if support.category == 'DIGITAL':
            if not DIGITAL_PATTERN.search(value):
                missing.append(
                    "Debe especificarse el tamaño del expediente digital en KB o MB porque el expediente está concluido."
                )

        elif support.category == 'FISICO':
            if not FISICO_PATTERN.search(value):
                missing.append(
                    "Debe especificarse la cantidad de fojas del expediente físico porque el expediente está concluido."
                )

        else:
            missing.append(
                "Debe especificarse el tamaño del expediente (en KB o MB para soporte digital, "
                "o la cantidad de fojas para soporte físico) porque el expediente está concluido."
            )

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
