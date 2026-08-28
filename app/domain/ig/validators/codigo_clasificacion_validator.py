from datetime import datetime

from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.models.row_context import RowContext
from app.domain.ig.parsing.codigo_clasificacion_parser import CodigoClasificacionParser
from app.domain.models.finding_type import FindingType
from app.domain.models.ig_codigo_validation_result import IGCodigoValidationResult


import logging

from app.domain.models.severity import Severity
from app.domain.models.validation_report import Observation

logger = logging.getLogger(__name__)


class CodigoClasificacionValidator:

    # hay excepciones
    # 1S.10 Alumnos -> Identificador: numero de cuenta
    # 4C.2 Trabajadores universitarios: Numero de trabajador asignado por DGP
    # 4C.9 Concursos de oposicion: Numero de plaza
    # 7C.11 Control de parque vehicular: Registro patrimonial asignado por la DGPU
    # 12C.3 Solicitudes de acceso a la informacion: Numero de folio de la solicitud
    # 11C.3 Solicitudes de acceso a la informacion (solo aplica para docuemntacion anterior al 24 de abril del 2024)
    # para estos casos en el array de secuencias por serie se guardara el valor tal cual como un array, para evitar duplicados
    SERIES_EXCEPCIONES = [
        "1S.10",
        "4C.2",
        "4C.9",
        "7C.11",
        "12C.3",
    ]

    FECHA_EXCEPCION_11C3 = datetime(2024, 6, 17)

    def __init__(self, parser: CodigoClasificacionParser):
        self.parser = parser
        self.secuencias_por_serie = {}

    def update_secuencias_por_serie(
        self,
        key: str,
        secuencia: str,
        es_excepcion: bool,
    ):

        if es_excepcion:
            if key not in self.secuencias_por_serie:
                self.secuencias_por_serie[key] = []
            self.secuencias_por_serie[key].append(secuencia)

        else:
            # actualizamos las secuencias
            if key not in self.secuencias_por_serie:
                self.secuencias_por_serie[key] = 0

            # aqui se suma uno pero ya se valido que si es el sig
            self.secuencias_por_serie[key] = (
                secuencia if secuencia else self.secuencias_por_serie[key]
            )

    def validate(
        self,
        context: RowContext,
        codigo_area: str,
    ):
        codigo = str(context.get(IGHeader.CLASIFICACION)).strip().replace(" ", "")
        fecha_apertura = context.get_datetime(IGHeader.APERTURA)

        if codigo == "" or codigo == None:
            return self.no_valid(
                "El código de clasificación está vacío.",
                context,
            )

        if fecha_apertura == None:
            return self.no_valid(
                "La fecha de apertura del expediente es inválida.",
                context,
            )

        if not isinstance(fecha_apertura, datetime):
            return self.no_valid(
                "La fecha de apertura del expediente no es un objeto datetime válido.",
                context,
                [f"Fecha de apertura inválida: {fecha_apertura}"],
            )

        try:
            codigo_clasificacion = self.parser.parse(codigo)
        except ValueError as e:
            # TODO: regresar error para mostrarlo al usuario en el reporte
            return self.no_valid(
                str(e),
                context,
                [f"Código de clasificación inválido: {codigo}"],
            )

        if (
            codigo_clasificacion.fondo != "UNAM"
            or codigo_clasificacion.serie == ""
            or codigo_clasificacion.area_universitaria == ""
            or codigo_clasificacion.area_productora == ""
            or codigo_clasificacion.anio_apertura == ""
            or codigo_clasificacion.secuencia == None
        ):
            # TODO: revisar este caso
            if codigo_clasificacion.anio_apertura != str(fecha_apertura.year):
                return self.no_valid(
                    f"Codigo de clasificacion invalido:",
                    context,
                    [f"Código de clasificación: {codigo}"],
                )

        if codigo_clasificacion.anio_apertura != str(fecha_apertura.year):
            return self.no_valid(
                f"El año de apertura del código de clasificación ({codigo_clasificacion.anio_apertura}) no coincide con el año de apertura del expediente ({fecha_apertura.year}).",
                context,
                [
                    f"Código de clasificación: {codigo}",
                    f"Fecha de apertura registrada: {fecha_apertura.strftime('%d/%m/%Y')}",
                ],
            )

        if codigo_clasificacion.area_universitaria != codigo_area:
            return self.no_valid(
                f"El área universitaria del código de clasificación ({codigo_clasificacion.area_universitaria}) no coincide con el área universitaria del expediente ({codigo_area}).",
                context,
            )

        es_excepcion = self.es_serie_excepcion(
            codigo_clasificacion.serie,
            fecha_apertura,
        )
        key = self.generate_key(codigo_clasificacion, es_excepcion)
        secuencias = self.secuencias_por_serie.get(key, [])

        if es_excepcion:
            if codigo_clasificacion.secuencia in secuencias:
                return self.no_valid(
                    f"Ya existe un expediente con el identificador "
                    f"{codigo_clasificacion.secuencia} para la serie "
                    f"{codigo_clasificacion.serie}.",
                    context,
                )

            self.update_secuencias_por_serie(
                key, codigo_clasificacion.secuencia, es_excepcion
            )
        else:
            ultima_secuencia = int(secuencias or 0)

            # intentamos hacer un cast
            try:
                secuencia = int(codigo_clasificacion.secuencia)
            except (TypeError, ValueError):
                return self.no_valid(
                    f"La secuencia del código de clasificación debe ser un número entero. "
                    f"Se encontró: {codigo_clasificacion.secuencia}.",
                    context,
                    [
                        f"Código de clasificación inválido: {codigo}",
                        f"Secuencia inválida: {codigo_clasificacion.secuencia}",
                    ],
                )

            if secuencia != ultima_secuencia + 1:
                return self.no_valid(
                    f"La secuencia es incorrecta. Se esperaba {ultima_secuencia + 1}, "
                    f"pero se encontró {secuencia}.",
                    context,
                    [f"Código de clasificación inválido: {codigo}"],
                )

            self.update_secuencias_por_serie(
                key, codigo_clasificacion.secuencia, es_excepcion
            )

        return []

    def no_valid(
        self,
        msg: str,
        context: RowContext,
        matches: list[str] | None = None,
    ) -> list[Observation]:
        matches = matches or []
        return [
            Observation(
                message=msg,
                matches=matches,
                type=FindingType.CODIGO_CLASIFICACION,
                severity=Severity.LOW,
                column_name=IGHeader.CLASIFICACION.value,
                register_number=context.get(IGHeader.REGISTRO),
                col=context.get_col(IGHeader.CLASIFICACION),
                row=context.row_idx,
            )
        ]

    def es_serie_excepcion(
        self,
        serie: str,
        fecha_apertura: datetime,
    ) -> bool:
        if serie in self.SERIES_EXCEPCIONES:
            return True

        if serie == "11C.3":
            return fecha_apertura < self.FECHA_EXCEPCION_11C3

        return False

    def generate_key(self, codigo_clasificacion, es_excepcion) -> str:
        prefix = ""
        if es_excepcion:
            prefix = "EXCEPCION-"
        return (
            f"{prefix}{codigo_clasificacion.serie}-{codigo_clasificacion.anio_apertura}"
        )
