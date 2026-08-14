from dataclasses import dataclass


@dataclass
class IGCodigoValidationResult:
    valid: bool
    message: str | None = None
    key: str | None = None
    secuencia: str | None = None
    serie: str | None = None
