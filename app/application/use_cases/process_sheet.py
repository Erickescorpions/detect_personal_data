from app.domain.ig.extractors.ig_footer_extractor import IGFooterExtractor
from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.models.row_context import RowContext
from app.domain.ig.models.sheet_analysis_result import SheetAnalysisResult
from app.domain.ig.services.apply_issues import apply_issues
from app.domain.ig.utils.row_utils import is_empty_row, is_year_separator
from app.domain.ig.validators.codigo_clasificacion_validator import (
    CodigoClasificacionValidator,
)
from app.domain.ig.validators.location_validator import LocationValidator
from app.domain.ig.validators.observation_validator import ObservationValidator
from app.domain.ig.validators.personal_data_validator import PersonalDataValidator
from app.domain.models.area_producer_catalog import AreaProducerCatalog
from app.domain.models.excel_file import ExcelFile
from app.domain.models.validation_report import Observation, SheetReport
from app.infrastructure.excel.excel_reader import ExcelReader
from app.infrastructure.persistence.analysis_sheet_store import save_analysis_sheet
from app.infrastructure.persistence.area_store import get_or_create_area_producer
from app.infrastructure.persistence.models.area_model import AreaModel
from app.infrastructure.persistence.report_serializer import ReportSerializer
from app.shared.string_utils import normalize_lower
from dataclasses import asdict
import os

import logging

logger = logging.getLogger(__name__)


def check_sheet_format(sheet_analysis, sheet_report: SheetReport):
    if not sheet_analysis.metadata.is_valid:
        for observation in sheet_analysis.metadata.observations:
            sheet_report.add(observation)

    if not sheet_analysis.headers.is_valid:
        for observation in sheet_analysis.headers.observations:
            sheet_report.add(observation)


def check_footer_format(footer, sheet_report: SheetReport):
    if not footer.is_valid:
        for observation in footer.observations:
            sheet_report.add(observation)


def apply_observation_of_codigo_clasificacion(
    sheet_report: SheetReport, observations: list[Observation]
):
    for observation in observations:
        sheet_report.add(observation)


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


def is_footer_row(row) -> bool:
    target = "el presente inventario"

    for value in row[:8]:
        if isinstance(value, str) and target in normalize_lower(value):
            return True

    return False


def is_valid_row_or_just_and_extension(context: RowContext) -> bool:
    """
    Determina si es una fila con todos los valores o si es una fila con solo valores extra de DOCUMENTACION que excedian el limite de alto de celda y se pusieron en una fila aparte, es decir, si es una fila de extension de DOCUMENTACION
    """
    registro_value = context.get(IGHeader.REGISTRO)

    if registro_value is None:
        return False

    try:
        return float(registro_value).is_integer()
    except (ValueError, TypeError):
        return False


def process_sheet(
    job_id: str,
    sheet_index: int,
    sheet_name: str,
    sheet_analysis: SheetAnalysisResult,
    catalog_areas: AreaProducerCatalog,
    area: AreaModel,
    validators: tuple[
        LocationValidator,
        PersonalDataValidator,
        ObservationValidator,
        CodigoClasificacionValidator,
    ],
    excel_instance: ExcelFile,
    excel_observations: dict,
    excel_reader: ExcelReader,
):
    # reporte por hoja
    sheet_report = SheetReport(sheet_name=sheet_name)

    logger.debug("Procesando hoja %s del job %s", sheet_name, job_id)

    # si hay errores en la hoja de encabezados no se procesa la hoja.
    if not sheet_analysis.headers.is_valid:
        logger.warning(
            "No se procesará la hoja %s del job %s debido a errores en los encabezados",
            sheet_name,
            job_id,
        )

        apply_issues(sheet_report, 0, sheet_analysis.headers.observations)
        save_analysis_sheet(sheet_name, asdict(sheet_report), sheet_index, job_id, None)
        return

    apply_issues(sheet_report, 0, sheet_analysis.metadata.observations)

    (
        location_validator,
        personal_data_validator,
        observation_validator,
        codigo_clasificacion_val,
    ) = validators

    # obtenemos la informacion del area productora y encabezados de la hoja
    area_info = catalog_areas.find_area(sheet_name)
    area_producer = get_or_create_area_producer(area_info, area.id)
    headers = sheet_analysis.headers
    cols_to_process = build_columns_map(headers.headers_map)
    data_row_start = headers.data_row_start

    sheet = excel_instance.get_sheet_by_name(sheet_name)
    rows = excel_reader.read_sheet(sheet, data_row_start)

    footer_row = -1
    last_register_number = -1

    for row_idx, row in enumerate(rows):
        if is_footer_row(row):
            footer_row = row_idx + data_row_start
            break

        if is_empty_row(row, cols_to_process) or is_year_separator(row):
            continue

        # TODO: validar los tipos de datos en las columnas a revisar

        register_number = row[cols_to_process.get(IGHeader.REGISTRO)]

        if register_number is not None:
            last_register_number = register_number
        elif last_register_number != -1:
            register_number = last_register_number

        # extraemos los valores de las columnas a revisar
        context = RowContext(
            row=row,
            row_idx=row_idx,
            cols_to_process=cols_to_process,
            register_number=register_number,
        )

        is_valid_row = is_valid_row_or_just_and_extension(context)

        try:
            if is_valid_row:
                observations = codigo_clasificacion_val.validate(
                    context, sheet_analysis.metadata.university_area_code
                )

                apply_issues(
                    sheet_report,
                    data_row_start,
                    observations,
                )

            if is_valid_row:
                observations, parse_result = location_validator.validate(
                    context,
                    catalog_areas.get_area_names(),
                )

                apply_issues(sheet_report, data_row_start, observations)

            observations = personal_data_validator.validate(context)
            apply_issues(sheet_report, data_row_start, observations)

            if is_valid_row:
                observations = observation_validator.validate(
                    context, parse_result.supports
                )

                apply_issues(sheet_report, data_row_start, observations)

        except Exception:
            excel_row = row_idx + data_row_start

            logger.exception(
                "Error | job=%s | hoja=%s | fila=%s", job_id, sheet_name, excel_row
            )

            raise

    footer = IGFooterExtractor().extract(sheet, footer_row)
    apply_issues(sheet_report, 0, footer.observations)

    # -------------------------------------------------------------------
    # --------  GUARDADO DE REPORTE Y GENERACION DE OBS EN EXCEL --------
    # -------------------------------------------------------------------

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

    excel_observations[sheet_name] = {}

    for observation in sheet_report.observations:
        if not observation.message:
            continue

        msg = observation.message

        if observation.matches:
            msg = f"{msg}\n- " + "\n- ".join(
                str(match) for match in observation.matches
            )

        key = (observation.row, observation.col)

        excel_observations[sheet_name].setdefault(key, []).append(msg)
