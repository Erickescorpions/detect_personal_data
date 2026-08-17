from re import S
from app.domain.ig.extractors.ig_footer_extractor import IGFooterExtractor
from app.domain.ig.models.sheet_analysis_result import SheetAnalysisResult
from app.domain.ig.parsing.codigo_clasificacion_parser import CodigoClasificacionParser
from app.domain.ig.services.apply_issues import apply_issues
from app.domain.ig.utils.row_utils import (
    build_row_cells,
    is_empty_row,
    is_year_separator,
)
from app.domain.ig.validators.codigo_clasificacion_validator import (
    CodigoClasificacionValidator,
)
from app.domain.models.area_producer_catalog import AreaProducerCatalog
from app.domain.models.excel_file import ExcelFile
from app.domain.ig.models.sheet_metadata import SheetMetadata
from app.domain.ig.models.ig_excel_structure import WorkbookData
from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.models.row_context import RowContext
from app.domain.models.severity import Severity
from app.domain.models.validation_report import Observation, Report, SheetReport
from app.infrastructure.persistence.analysis_sheet_store import save_analysis_sheet
from app.infrastructure.persistence.area_store import get_or_create_area_producer
from app.domain.ig.validators.location_validator import LocationValidator
from app.domain.ig.validators.observation_validator import ObservationValidator
from app.domain.ig.validators.personal_data_validator import PersonalDataValidator
from app.infrastructure.excel.add_comment_to_excel import add_comment_to_excel
from app.infrastructure.excel.excel_reader import ExcelReader
from app.infrastructure.persistence.models.area_model import AreaModel
from app.infrastructure.persistence.report_serializer import ReportSerializer
from app.shared.excel_utils import build_cell_reference
from dataclasses import asdict
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill

import logging

logger = logging.getLogger(__name__)


def check_sheet_format(sheet_analysis, sheet_report: SheetReport):
    if not sheet_analysis.metadata.is_valid:
        for observation in sheet_analysis.metadata.observations:
            cell_ref = build_cell_reference(observation.row, observation.col, 0)
            sheet_report.add(observation)

    if not sheet_analysis.headers.is_valid:
        for observation in sheet_analysis.headers.observations:
            sheet_report.add(observation)


def check_footer_format(footer, sheet_report: SheetReport):
    if not footer.is_valid:
        for observation in footer.observations:
            sheet_report.add(observation)


def apply_observation_of_codigo_clasificacion(
    msg,
    sheet_report: SheetReport,
    row,
    col,
    register_number,
    matches=[],
):
    if msg:
        sheet_report.add(
            Observation(
                message=msg,
                matches=matches,
                row=row,
                col=col,
                severity=Severity.MEDIUM,
                column_name=IGHeader.CLASIFICACION.value,
                register_number=register_number,
                type="codigo de clasificacion",
            )
        )


def build_columns_map(headers_map):
    columns_map = {
        IGHeader.REGISTRO: headers_map[IGHeader.REGISTRO] - 1,
        IGHeader.APERTURA: headers_map[IGHeader.APERTURA] - 1,
        IGHeader.CLASIFICACION: headers_map[IGHeader.CLASIFICACION] - 1,
        IGHeader.EXPEDIENTE: headers_map[IGHeader.EXPEDIENTE] - 1,
        IGHeader.DOCUMENTACION: headers_map[IGHeader.DOCUMENTACION] - 1,
        IGHeader.UBICACION: headers_map[IGHeader.UBICACION] - 1,
        IGHeader.OBSERVACIONES: headers_map[IGHeader.OBSERVACIONES] - 1,
        IGHeader.CIERRE: headers_map[IGHeader.CIERRE] - 1,
    }

    return columns_map


def find_data_limit(ws, registro_col) -> tuple[int, int]:
    """
    devuelve una tupla (last_record_row, footer_row) donde:
    - last_record_row: el índice de la última fila que contiene un valor no vacío en la columna "registro".
    - footer_row: el índice de la fila donde comienza el pie de página, identificado por la presencia de la cadena "el presente inventario" en cualquiera de las 5 primeras columnas.
    """
    target = "el presente inventario"

    last_record_row = -1

    for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        footer_values = row[:5]

        for value in footer_values:

            if not isinstance(value, str):
                continue

            normalized = value.strip().lower()

            if target in normalized:
                return last_record_row, i

        registro_value = row[registro_col]

        if registro_value is None:
            continue

        if str(registro_value).strip():
            last_record_row = i

    return -1, -1


def is_valid_row_or_just_and_extension(context: RowContext) -> bool:
    """
    Determina si es una fila con todos los valores o si es una fila con solo valores extra de DOCUMENTACION que excedian el limite de alto de celda y se pusieron en una fila aparte, es decir, si es una fila de extension de DOCUMENTACION
    """
    # para verificar esto, la fila debe tener # de registro
    registro_value = context.get(IGHeader.REGISTRO)

    if not registro_value or not str(registro_value).strip():
        return False

    return True


def process_sheet(
    sheet_analysis: SheetAnalysisResult,
    catalog_areas: AreaProducerCatalog,
    sheet_name: str,
    sheet_index: int,
    validators: tuple[LocationValidator, PersonalDataValidator, ObservationValidator],
    job_id: str,
    excel_instance: ExcelFile,
    excel_instance_w: ExcelFile,
    excel_reader: ExcelReader,
    area: AreaModel,
    relleno_amarillo: PatternFill,
):
    # reporte por hoja
    sheet_report = SheetReport(sheet_name=sheet_name)

    location_validator, personal_data_validator, observation_validator = validators

    check_sheet_format(sheet_analysis, sheet_report)

    if not sheet_analysis.headers.is_valid:
        save_analysis_sheet(sheet_name, asdict(sheet_report), sheet_index, job_id, None)
        return

    area_info = catalog_areas.find_area(sheet_name)

    area_producer = get_or_create_area_producer(area_info, area.id)

    sheet = excel_instance.get_sheet_by_name(sheet_name)

    changes = []
    headers = sheet_analysis.headers
    data_row_start = headers.data_row_start
    data_row_end, footer_row = find_data_limit(
        sheet, headers.headers_map[IGHeader.REGISTRO]
    )

    footer = IGFooterExtractor().extract(sheet, footer_row)
    check_footer_format(footer, sheet_report)

    rows = excel_reader.read_sheet(sheet, data_row_start, data_row_end)

    cols_to_process = build_columns_map(headers.headers_map)

    secuencias_por_serie = {}
    codigo_clasificacion_val = CodigoClasificacionValidator(CodigoClasificacionParser())

    for row_idx, row in enumerate(rows):
        if is_empty_row(row, cols_to_process) or is_year_separator(row):
            continue

        cells = build_row_cells(row, cols_to_process)

        # TODO: validar los tipos de datos en las columnas a revisar

        # extraemos los valores de las columnas a revisar
        context = RowContext(
            row=row,
            row_idx=row_idx,
            cols_to_process=cols_to_process,
            cells=cells,
        )

        try:
            if is_valid_row_or_just_and_extension(context):
                codigo_result = codigo_clasificacion_val.validate(
                    context.get(IGHeader.CLASIFICACION),
                    context.get_datetime(IGHeader.APERTURA),
                    sheet_analysis.metadata.university_area_code,
                    secuencias_por_serie,
                )

                apply_observation_of_codigo_clasificacion(
                    codigo_result.message,
                    sheet_report,
                    row_idx + data_row_start,
                    context.get_col(IGHeader.CLASIFICACION),
                    context.get(IGHeader.REGISTRO),
                    codigo_result.matches,
                )

                # actualizamos las secuencias
                match codigo_result.serie:
                    case "1S.10":
                        if codigo_result.key not in secuencias_por_serie:
                            secuencias_por_serie[codigo_result.key] = []
                        secuencias_por_serie[codigo_result.key].append(
                            codigo_result.secuencia
                        )

                    case "4C.2":
                        if codigo_result.key not in secuencias_por_serie:
                            secuencias_por_serie[codigo_result.key] = []
                        secuencias_por_serie[codigo_result.key].append(
                            codigo_result.secuencia
                        )

                    case "4C.9":
                        if codigo_result.key not in secuencias_por_serie:
                            secuencias_por_serie[codigo_result.key] = []
                        secuencias_por_serie[codigo_result.key].append(
                            codigo_result.secuencia
                        )

                    case "7C.11":
                        if codigo_result.key not in secuencias_por_serie:
                            secuencias_por_serie[codigo_result.key] = []
                        secuencias_por_serie[codigo_result.key].append(
                            codigo_result.secuencia
                        )

                    case "12C.3":
                        if codigo_result.key not in secuencias_por_serie:
                            secuencias_por_serie[codigo_result.key] = []
                        secuencias_por_serie[codigo_result.key].append(
                            codigo_result.secuencia
                        )

                    case _:
                        if codigo_result.key not in secuencias_por_serie:
                            secuencias_por_serie[codigo_result.key] = 0

                        # aqui se suma uno pero ya se valido que si es el sig
                        secuencias_por_serie[codigo_result.key] = (
                            codigo_result.secuencia
                            if codigo_result.secuencia
                            else secuencias_por_serie[codigo_result.key]
                        )

            if is_valid_row_or_just_and_extension(context):
                observations, parse_result = location_validator.validate(
                    context,
                    catalog_areas.get_area_names(),
                )

                apply_issues(observations, cells, sheet_report, data_row_start)

            observations = personal_data_validator.validate(context)
            apply_issues(observations, cells, sheet_report, data_row_start)

            if is_valid_row_or_just_and_extension(context):
                observations = observation_validator.validate(
                    context, parse_result.supports
                )

                apply_issues(observations, cells, sheet_report, data_row_start)

        except Exception:
            excel_row = row_idx + data_row_start

            logger.exception(
                "Error | job=%s | hoja=%s | fila=%s", job_id, sheet_name, excel_row
            )

            raise

        # agregamos los comentarios inmediatamente
        for _, col_index in cols_to_process.items():
            if not cells[col_index].is_valid:
                changes.append(
                    (
                        row_idx + data_row_start,
                        col_index + 1,
                        cells[col_index].suggestion_message,
                    )
                )

    # -------------------------------------------------------------------
    # -------------  GUARDADO DE REPORTE Y CAMBIOS EN EXCEL -------------
    # -------------------------------------------------------------------
    book = excel_instance_w.get_sheet_by_name(sheet_name)

    # guardando el reporte por hoja en la bd para mostrarlo posteriormente en el front
    if sheet_report.is_empty:
        save_analysis_sheet(sheet_name, None, sheet_index, job_id, area_producer.id)
    else:
        save_analysis_sheet(
            sheet_name,
            ReportSerializer.serialize(sheet_report),
            sheet_index,
            job_id,
            area_producer.id,
        )

    for row_excel, col_excel, message in changes:
        cell = book.cell(row=row_excel, column=col_excel)

        if isinstance(cell, MergedCell):
            continue

        if message:
            cell.fill = relleno_amarillo
            add_comment_to_excel(cell, message)
