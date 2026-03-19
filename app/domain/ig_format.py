from dataclasses import dataclass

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
