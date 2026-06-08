from dataclasses import dataclass
from enum import StrEnum


class IGHeader(StrEnum):
    REGISTRO = 'NUMERO DE REGISTRO'
    CLASIFICACION = 'CODIGO DE CLASIFICACION'
    EXPEDIENTE = 'NOMBRE DEL EXPEDIENTE'
    DOCUMENTACION = 'DOCUMENTACION'
    APERTURA = 'APERTURA'
    CIERRE = 'CIERRE'
    AT = 'AT'
    AC = 'AC'
    UBICACION = 'UBICACION'
    OBSERVACIONES = 'OBSERVACIONES'


@dataclass(frozen=True)
class IGFormat:
    expected_columns: int = 10
    data_end_offset: int = 12

    metadata_required = [
        "INVENTARIO GENERAL",
        "FONDO:",
        "AREA UNIVERSITARIA:",
        "CODIGO DEL AREA UNIVERSITARIA:",
        "TIPO DE ARCHIVO:",
        "AREA PRODUCTORA:",
        "CLAVE DEL AREA PRODUCTORA:",
        "FECHA DE ENTREGA:"
    ]


    required_headers: tuple[str, ...] = (
        IGHeader.REGISTRO,
        IGHeader.CLASIFICACION,
        IGHeader.EXPEDIENTE,
        IGHeader.DOCUMENTACION,
        IGHeader.APERTURA,
        IGHeader.CIERRE,
        IGHeader.AT,
        IGHeader.AC,
        IGHeader.UBICACION,
        IGHeader.OBSERVACIONES
    )

    subheaders: tuple[str, ...] = (
        IGHeader.APERTURA,
        IGHeader.CIERRE,
        IGHeader.AT,
        IGHeader.AC
    )
