from app.domain.ig.models.ig_observation import ObservationResult
from app.domain.ig.models.ig_parsing import SupportMatch
from app.domain.models.detection_result import DetectionResult, Detections
from app.domain.models.severity import Severity
from app.shared.date_utils import has_valid_date
from app.shared.string_utils import normalize
from app.domain.detectors.location.specific_location_detector import (
    SpecificLocationDetector,
)
import re
from datetime import datetime

FOJAS_TERMS = [
    "FOJA",
    "FOJAS",
    "HOJA",
    "HOJAS",
    "FJS",
]

DIGITAL_SIZE_TERMS = [
    "KB",
    "MB",
    "GB",
]


def build_alternatives_pattern(values: list[str]) -> str:
    return "|".join(re.escape(v) for v in values)


fojas_pattern = build_alternatives_pattern(FOJAS_TERMS)

digital_pattern = build_alternatives_pattern(DIGITAL_SIZE_TERMS)

FISICO_PATTERN = re.compile(
    rf"\b("
    rf"\d+\s*({fojas_pattern})(\s+UTILES)?"
    rf"|"
    rf"({fojas_pattern})(\s+UTILES)?\s*\d+"
    rf")\b",
    re.IGNORECASE,
)

DIGITAL_PATTERN = re.compile(rf"\b\d+(\.\d+)?\s*({digital_pattern})\b", re.IGNORECASE)

SUPPORT_PATTERN = re.compile(
    r"SOPORTE\s+"
    r"(HIBRIDO|FISICO|DIGITAL|ELECTRONICO)"
    r"(\s*(Y|/|&)\s*(FISICO|DIGITAL|ELECTRONICO))*"
)

PHYSICAL_SUPPORT_TERMS = [
    "SOPORTE FISICO",
    "DOCUMENTO FISICO",
    "DOCUMENTACION FISICA",
    "EXPEDIENTE FISICO",
]

DIGITAL_SUPPORT_TERMS = [
    "SOPORTE DIGITAL",
    "SOPORTE ELECTRONICO",
    "DOCUMENTO DIGITAL",
]


def contains_any(text, values):

    return any(term in text for term in values)


def unique_supports_by_category(supports: list[SupportMatch]) -> list[SupportMatch]:
    seen = set()
    unique = []

    for support in supports:
        if support.category not in seen:
            unique.append(support)
            seen.add(support.category)

    return unique


def indicate_type_support(value: str, supports: list[SupportMatch]) -> list[str]:
    """
    Devuelve lista de soportes faltantes.
    Si la lista está vacía, todo está correcto.
    """

    value = normalize(value)

    missing = []

    value_upper = value.upper()

    found_supports = set(
        re.findall(
            r"\b(HIBRIDO|FISICO|DIGITAL|ELECTRONICO)\b",
            value_upper,
        )
    )

    regex_has_hibrido = "HIBRIDO" in found_supports

    regex_has_digital = (
        bool(found_supports & {"DIGITAL", "ELECTRONICO"}) or regex_has_hibrido
    )

    regex_has_fisico = "FISICO" in found_supports or regex_has_hibrido

    has_hibrido = regex_has_hibrido
    has_fisico = regex_has_fisico
    has_digital = regex_has_digital

    if not supports:
        if not has_digital and not has_fisico and not has_hibrido:
            missing.append(
                "No se identificó el tipo de soporte. Debe indicarse el tipo soporte en el que se resguarda el expediente (por ejemplo: SOPORTE FÍSICO, SOPORTE DIGITAL o SOPORTE HÍBRIDO)."
            )

    unique_supports = unique_supports_by_category(supports)

    for support in unique_supports:

        if support.category == "DIGITAL":
            if not (has_digital or has_hibrido):
                missing.append(
                    f"De acuerdo con el tipo de soporte especificado en la columna 'UBICACIÓN' ({support.canonical}), es necesario indicar: SOPORTE DIGITAL."
                )

        elif support.category == "FISICO":
            if not (has_fisico or has_hibrido):
                missing.append(
                    f"De acuerdo con el tipo de soporte especificado en la columna 'UBICACIÓN' ({support.canonical}), es necesario indicar: SOPORTE FISICO."
                )

        else:
            missing.append(
                'No se identificó un tipo de soporte válido. Debe indicarse en la columna "UBICACIÓN" el soporte en el que se resguarda el expediente (por ejemplo: SOPORTE FÍSICO, SOPORTE DIGITAL o SOPORTE HÍBRIDO).'
            )

    return missing


def review_size_record(value: str, supports: list[SupportMatch]) -> list[str]:
    """
    Devuelve lista de especificaciones de tamaño faltantes.
    """
    value = normalize(value)
    missing = []

    if not supports:
        if not DIGITAL_PATTERN.search(value) and not FISICO_PATTERN.search(value):
            missing.append(
                "Debe especificarse el tamaño del expediente (en KB o MB para soporte digital, "
                "o la cantidad de fojas para soporte físico) porque el expediente está concluido."
            )

    unique_supports = unique_supports_by_category(supports)

    for support in unique_supports:
        if support.category == "DIGITAL":
            if not DIGITAL_PATTERN.search(value):
                missing.append(
                    "Debe especificarse el tamaño del expediente digital en KB o MB porque el expediente está concluido."
                )

        elif support.category == "FISICO":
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

    value = normalize(value)

    pattern = (
        rf"\b("
        rf"\d+(\.\d+)?\s*({digital_pattern})"
        rf"|"
        rf"\d+\s*({fojas_pattern})(\s+UTILES)?"
        rf"|"
        rf"({fojas_pattern})(\s+UTILES)?\s*\d+"
        rf")\b"
    )

    return re.sub(pattern, "_TAM_EXPEDIENTE_", value, flags=re.IGNORECASE)


def observations_review(
    observation_text: str, date_end: datetime | None, supports: list[SupportMatch]
):
    missing_supports = indicate_type_support(observation_text, supports)

    if has_valid_date(date_end):
        missing_sizes = review_size_record(observation_text, supports)
    else:
        missing_sizes = []

    detections = []

    for ms in missing_supports:
        detections.append(
            DetectionResult(
                type=Detections.SIN_SOPORTES_DOCUMENTALES,
                severity=Severity.LOW,
                matches=[],
                message=ms,
            )
        )

    for ms in missing_sizes:
        detections.append(
            DetectionResult(
                type=Detections.SIN_TAMANO_EXPEDIENTE,
                severity=Severity.LOW,
                matches=[],
                message=ms,
            )
        )

    observation_protected = protect_size_specification(observation_text)
    sld = SpecificLocationDetector()
    # violations = sld.check(observation_protected)
    # if violations:
    #     has_specific_location = len(violations) > 0
    # else:
    #     has_specific_location = False

    # return ObservationResult(
    #     has_support_type=len(missing_supports) == 0,
    #     has_size_specification=len(missing_sizes) == 0,
    #     # has_specific_location=has_specific_location,
    #     missing_supports=missing_supports,
    #     missing_sizes=missing_sizes,
    # )

    return detections
