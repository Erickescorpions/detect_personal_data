from enum import StrEnum


class FindingType(StrEnum):

    # GENERAL
    NO_IDENTIFICADO = "No identificado"

    # Metadatos
    IDENTIFICACION_IG = "Identificación de IG"
    # Encabezados
    ENCABEZADO_IG = "Encabezado de IG"

    # Cierre del inventario
    FOOTER = "Datos de control del inventario"
    # Codigo de clasificacion
    CODIGO_CLASIFICACION = "Código de clasificación"

    # UBICACION
    INFORMACION_RESERVADA = "Información reservada"
    UBICACION_INCOMPLETA = "Ubicación incompleta"
    FORMATO = "Formato"

    # DATOS PERSONALES
    INFORMACION_CONFIDENCIAL = "Información confidencial"

    ELEMENTOS_IDENTIFICACION_CONTROL_SEGUIMIENTO = (
        "Elementos de identificación, control o seguimiento"
    )
