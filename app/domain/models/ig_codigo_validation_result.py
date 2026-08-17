from dataclasses import dataclass, field


@dataclass
class IGCodigoValidationResult:
    valid: bool
    message: str | None = None
    key: str | None = None
    secuencia: str | None = None
    serie: str | None = None
    matches: list[str] = field(default_factory=list)
