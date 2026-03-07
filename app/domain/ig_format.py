from dataclasses import dataclass

@dataclass(frozen=True)
class IGFormat:
    expected_columns: int = 10
    data_end_offset: int = 12

    required_headers: tuple[str, ...] = (
        'NUMERO DE REGISTRO',
        'CODIGO DE CLASIFICACION',
        'NOMBRE DEL EXPEDIENTE',
        'DOCUMENTACION',
        'APERTURA',
        'CIERRE',
        'AT',
        'AC',
        'UBICACION',
        'OBSERVACIONES'
    )

    subheaders: tuple[str, ...] = (
        'APERTURA',
        'CIERRE',
        'AT',
        'AC'
    )
