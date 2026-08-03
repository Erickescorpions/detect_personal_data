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

    metadata_fields = {
        "FONDO:": "fondo",
        "AREA UNIVERSITARIA:": "university_area",
        "CODIGO DEL AREA UNIVERSITARIA:": "university_area_code",
        "TIPO DE ARCHIVO:": "file_type",
        "AREA PRODUCTORA:": "producer_area",
        "CLAVE DEL AREA PRODUCTORA:": "producer_key",
        "FECHA DE ENTREGA:": "delivery_date",
    }

    metadata_scan_rows = 12
    metadata_scan_columns = 8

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
