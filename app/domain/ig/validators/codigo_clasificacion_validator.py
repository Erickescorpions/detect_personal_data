from datetime import datetime

from app.domain.ig.parsing.codigo_clasificacion_parser import CodigoClasificacionParser
from app.domain.models.ig_codigo_validation_result import IGCodigoValidationResult


import logging

logger = logging.getLogger(__name__)


class CodigoClasificacionValidator:
    SERIES_EXCEPCIONES = [
        "1S.10",
        "4C.2",
        "4C.9",
        "7C.11",
        "12C.3",
    ]

    def __init__(self, parser: CodigoClasificacionParser):
        self.parser = parser

    def validate(
        self,
        codigo: str,
        fecha_apertura: datetime,
        codigo_area: str,
        secuencias_por_serie: dict,
    ):
        if codigo == "" or codigo == None:
            return self.no_valid("El código de clasificación está vacío.")

        if fecha_apertura == None:
            return self.no_valid("La fecha de apertura del expediente es inválida.")

        if not isinstance(fecha_apertura, datetime):
            return self.no_valid(
                "La fecha de apertura del expediente no es un objeto datetime válido."
            )

        try:
            codigo_clasificacion = self.parser.parse(codigo)
        except ValueError as e:
            # TODO: regresar error para mostrarlo al usuario en el reporte
            return self.no_valid(str(e))

        if (
            codigo_clasificacion.fondo != "UNAM"
            or codigo_clasificacion.serie == ""
            or codigo_clasificacion.area_universitaria == ""
            or codigo_clasificacion.area_productora == ""
            or codigo_clasificacion.anio_apertura == ""
            or codigo_clasificacion.secuencia == None
        ):
            if codigo_clasificacion.anio_apertura != str(fecha_apertura.year):
                return self.no_valid(
                    f"El año de apertura del código de clasificación ({codigo_clasificacion.anio_apertura}) no coincide con el año de apertura del expediente ({fecha_apertura.year})."
                )

        if codigo_clasificacion.anio_apertura != str(fecha_apertura.year):
            return self.no_valid(
                f"El año de apertura del código de clasificación ({codigo_clasificacion.anio_apertura}) no coincide con el año de apertura del expediente ({fecha_apertura.year})."
            )

        if codigo_clasificacion.area_universitaria != codigo_area:
            return self.no_valid(
                f"El área universitaria del código de clasificación ({codigo_clasificacion.area_universitaria}) no coincide con el área universitaria del expediente ({codigo_area})."
            )

        key = codigo_clasificacion.key()

        # print("Codigo clasificacion key: ", key)
        # print("Codigo clasificion secuencia: ", codigo_clasificacion.secuencia)
        # print(
        #     "Codigo de clasificacion secuencia tipo: ",
        #     type(codigo_clasificacion.secuencia),
        #     end="\n\n",
        # )

        # hay excepciones
        # 1S.10 Alumnos -> Identificador: numero de cuenta
        # 4C.2 Trabajadores universitarios: Numero de trabajador asignado por DGP
        # 4C.9 Concursos de oposicion: Numero de plaza
        # 7C.11 Control de parque vehicular: Registro patrimonial asignado por la DGPU
        # 12C.3 Solicitudes de acceso a la informacion: Numero de folio de la solicitud
        # para estos casos en el array de secuencias por serie se guardara el valor tal cual como un array, para evitar duplicados

        match codigo_clasificacion.serie:
            case "1S.10":
                if codigo_clasificacion.secuencia in secuencias_por_serie:
                    return self.no_valid(
                        f"Ya existe un expediente con el numero de cuenta {codigo_clasificacion.secuencia} en el codigo de clasificacion para la serie {codigo_clasificacion.serie}."
                    )

            case "4C.2":
                if codigo_clasificacion.secuencia in secuencias_por_serie:
                    return self.no_valid(
                        f"Ya existe un expediente con el numero de trabajador {codigo_clasificacion.secuencia} en el codigo de clasificacion para la serie {codigo_clasificacion.serie}."
                    )

            case "4C.9":
                if codigo_clasificacion.secuencia in secuencias_por_serie:
                    return self.no_valid(
                        f"Ya existe un expediente con el numero de plaza {codigo_clasificacion.secuencia} en el codigo de clasificacion para la serie {codigo_clasificacion.serie}."
                    )

            case "7C.11":
                if codigo_clasificacion.secuencia in secuencias_por_serie:
                    return self.no_valid(
                        f"Ya existe un expediente con el registro patrimonial {codigo_clasificacion.secuencia} en el codigo de clasificacion para la serie {codigo_clasificacion.serie}."
                    )
            case "12C.3":
                if codigo_clasificacion.secuencia in secuencias_por_serie:
                    return self.no_valid(
                        f"Ya existe un expediente con el numero de folio {codigo_clasificacion.secuencia} en el codigo de clasificacion para la serie {codigo_clasificacion.serie}."
                    )
            case _:
                ultima_secuencia = int(
                    secuencias_por_serie[key] if secuencias_por_serie.get(key) else 0
                )

                # intentamos hacer un cast
                try:
                    secuencia = int(codigo_clasificacion.secuencia)
                except (TypeError, ValueError):
                    return self.no_valid(
                        f"La secuencia del código de clasificación debe ser un número entero. "
                        f"Se encontró: {codigo_clasificacion.secuencia}.",
                        [
                            f"Código de clasificación inválido: {codigo}",
                            f"Secuencia inválida: {codigo_clasificacion.secuencia}",
                        ],
                    )

                if secuencia != ultima_secuencia + 1:
                    return self.no_valid(
                        f"La secuencia es incorrecta. Se esperaba {ultima_secuencia + 1}, "
                        f"pero se encontró {secuencia}.",
                        [f"Código de clasificación inválido: {codigo}"],
                    )

        return IGCodigoValidationResult(
            valid=True,
            key=key,
            secuencia=codigo_clasificacion.secuencia,
            serie=codigo_clasificacion.serie,
        )

    def no_valid(self, msg, matches=[]):
        return IGCodigoValidationResult(valid=False, message=msg, matches=matches)
