from dataclasses import dataclass


class Violation:
    UBICACION_ESPECIFICA = "UBICACION_ESPECIFICA"
    DATOS_PERSONALES = "DATOS_PERSONALES"


@dataclass
class ViolationDetail:
    type: str
    message: str
    matches: list[str]
