from dataclasses import dataclass
from app.domain.models.severity import Severity
from enum import StrEnum


class Detections(StrEnum):
    # Datos personales
    DATOS_PERSONALES = "DATOS_PERSONALES"

    # Ubicación específica
    INVENTORY_REFERENCE = "INVENTORY_REFERENCE"
    COMPUTER_NAME = "COMPUTER_NAME"
    CLOUD_PATH = "CLOUD_PATH"
    INSTITUTIONAL_SYSTEM = "INSTITUTIONAL_SYSTEM"
    PHYSICAL_LOCATION_REFERENCE = "PHYSICAL_LOCATION_REFERENCE"

    # Reglas estructurales
    AREA_PRODUCTORA_FALTANTE = "AREA_PRODUCTORA_FALTANTE"
    AREA_PRODUCTORA_NO_CATALOGADA = "AREA_PRODUCTORA_NO_CATALOGADA"
    SOPORTE_FALTANTE = "SOPORTE_FALTANTE"
    SOPORTE_NO_RECONOCIDO = "SOPORTE_NO_RECONOCIDO"
    FORMATO_UBICACION_INVALIDO = "FORMATO_UBICACION_INVALIDO"


@dataclass
class DetectionResult:
    type: str
    matches: list[str]
    severity: Severity
    message: str | None = None
