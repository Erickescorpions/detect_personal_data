from app.application.services.apply_issues import apply_issues
from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.ig.row_utils import build_row_cells, is_empty_row, is_year_separator
from app.domain.models.ig_format import IGHeader
from app.domain.models.row_context import RowContext
from app.domain.models.validation_report import SheetReport
from app.domain.parsing.Parser import Parser
from app.domain.services.analysis_sheet_service import create_analysis_sheet
from app.domain.services.area_service import (
    get_or_create_area,
    update_area_sent_info,
    get_or_create_area_producer,
)
from app.domain.services.personal_data_review_service import PersonalDataReviewService
from app.domain.services.location_review_service import LocationReviewService
from app.domain.validators.location_validator import LocationValidator
from app.domain.validators.observation_validator import ObservationValidator
from app.domain.validators.personal_data_validator import PersonalDataValidator
from app.extensions import db
from app.infrastructure.excel.add_comment_to_excel import add_comment_to_excel
from app.domain.services.ig.ig_excel_analyzer import IGExcelAnalyzer
from app.infrastructure.excel.excel_reader import ExcelReader
from app.infrastructure.excel.excel_loader import load_workbooks
from app.infrastructure.persistence.job_store import update_job
from app.shared.excel_utils import append_message
from dataclasses import asdict
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill
from sqlalchemy.exc import SQLAlchemyError
from app.domain.detectors.personal_data.personal_data_detector import (
    PersonalDataDetector as PDD2,
)
import os
import traceback

import logging

logger = logging.getLogger(__name__)


def analyze_ig(excel_instance):
    excel_analyzer = IGExcelAnalyzer()
    excel_analysis = excel_analyzer.analyze(excel_instance)
    return excel_analysis


def resolve_university_area(university_area_name):
    if not university_area_name:
        raise InvalidFormat(
            "No se pudo determinar el área universitaria a la que pertenece el IG"
        )

    return get_or_create_area(university_area_name)


def find_data_limit(ws, registro_col):
    target = "el presente inventario"

    last_record_row = -1

    for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        footer_values = row[:5]

        for value in footer_values:

            if not isinstance(value, str):
                continue

            normalized = value.strip().lower()

            if target in normalized:
                return last_record_row

        registro_value = row[registro_col]

        if registro_value is None:
            continue

        if str(registro_value).strip():
            last_record_row = i

    return -1


def build_validators():
    parser = Parser()
    location_validator = LocationValidator(parser, LocationReviewService())
    personal_data_validator = PersonalDataValidator(PersonalDataReviewService(PDD2()))
    observation_validator = ObservationValidator()

    return (
        location_validator,
        personal_data_validator,
        observation_validator,
    )


def build_columns_map(headers):
    columns_map = {
        IGHeader.EXPEDIENTE: headers.headers_map[IGHeader.EXPEDIENTE] - 1,
        IGHeader.DOCUMENTACION: headers.headers_map[IGHeader.DOCUMENTACION] - 1,
        IGHeader.UBICACION: headers.headers_map[IGHeader.UBICACION] - 1,
        IGHeader.OBSERVACIONES: headers.headers_map[IGHeader.OBSERVACIONES] - 1,
        IGHeader.CIERRE: headers.headers_map[IGHeader.CIERRE] - 1,
    }

    return columns_map


def process_ig(app, job_id, file_path, filename, temp_folder):

    with app.app_context():
        try:
            logger.info("Iniciando proceso para el job: %s", job_id)

            excel_instance, excel_instance_w = load_workbooks(file_path)
            excel_analysis = analyze_ig(excel_instance)
            area = resolve_university_area(excel_analysis.data.university_area)
            (
                location_validator,
                personal_data_validator,
                observation_validator,
            ) = build_validators()

            relleno_amarillo = PatternFill(
                start_color="FFFFFF00", end_color="FFFFFF00", fill_type="solid"
            )

            ig_reader = ExcelReader()
            for i, sheet_name in enumerate(excel_analysis.data.sheet_names):
                # reporte por hoja

                analysis = excel_analysis.sheets_analysis[sheet_name]
                sheet_report = SheetReport()
                if not analysis.metadata.is_valid:
                    for error in analysis.metadata.errors:
                        sheet_report.add_format_error(error)

                if not analysis.headers.is_valid:
                    for error in analysis.headers.errors:
                        sheet_report.add_format_error(error)

                    create_analysis_sheet(
                        sheet_name,
                        asdict(sheet_report),
                        i,
                        job_id,
                        None,
                    )

                    continue

                area_info = excel_analysis.data.catalog_areas.find_area(sheet_name)
                # -------------------------------------------------------------------
                # -------------  REGISTRO DE AREA PRODUCTORA EN BD ------------------
                # -------------------------------------------------------------------
                area_producer = get_or_create_area_producer(area_info, area.id)
                changes = []
                headers = analysis.headers

                sheet = excel_instance.get_sheet_by_name(sheet_name)

                data_row_start = sheet.data_row_start
                data_row_end = find_data_limit(
                    sheet,
                    headers.headers_map[IGHeader.REGISTRO],
                    find_data_limit(sheet, headers.headers_map[IGHeader.REGISTRO]),
                )

                sheet = ig_reader.read_sheet(sheet, data_row_start, data_row_end)

                cols_to_process = build_columns_map(headers.headers_map)

                for row_idx, row in enumerate(sheet.rows):
                    if is_empty_row(row, cols_to_process) or is_year_separator(row):
                        continue

                    cells = build_row_cells(row, cols_to_process)

                    # extraemos los valores de las columnas a revisar
                    context = RowContext(
                        row=row,
                        row_idx=row_idx,
                        cols_to_process=cols_to_process,
                        cells=cells,
                    )

                    issues, parse_result = location_validator.validate(
                        context,
                        excel_analysis.data.catalog_areas.get_area_names(),
                    )

                    apply_issues(
                        issues, cells, sheet_report, data_row_start, append_message
                    )

                    issues = personal_data_validator.validate(context)

                    apply_issues(
                        issues, cells, sheet_report, data_row_start, append_message
                    )

                    issues = observation_validator.validate(
                        context, parse_result.supports
                    )

                    apply_issues(
                        issues, cells, sheet_report, data_row_start, append_message
                    )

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
                if not sheet_report.categorias and not sheet_report.formato:
                    create_analysis_sheet(sheet_name, None, i, job_id, area_producer.id)
                else:
                    create_analysis_sheet(
                        sheet_name, asdict(sheet_report), i, job_id, area_producer.id
                    )

                for row_excel, col_excel, message in changes:
                    cell = book.cell(row=row_excel, column=col_excel)

                    if isinstance(cell, MergedCell):
                        continue

                    if message:
                        cell.fill = relleno_amarillo
                        add_comment_to_excel(cell, message)

            logger.info("Terminando revision para el job: %s", job_id)

            file_path_output = os.path.join(temp_folder, "analizado_" + filename)
            excel_instance_w.save_workbook(file_path_output)

            update_area_sent_info(area.id)
            update_job(
                job_id, status="done", output_path=file_path_output, area_id=area.id
            )

            logger.info("Proceso terminado para el job: %s", job_id)
        # cachamos excepcion de bd para evitar que quede bloqueada la sesion
        except SQLAlchemyError as db_error:
            db.session.rollback()
            update_job(job_id, status="error")
            traceback_str = traceback.format_exc()
            logger.error(
                "Error de base de datos en el job: %s\n%s", job_id, traceback_str
            )

        except InvalidFormat as e:
            update_job(
                job_id,
                status="error",
                error_message=e.message,
                error_type="INVALID_FORMAT",
            )

        except Exception as e:
            update_job(job_id, status="error")
            traceback_str = traceback.format_exc()
            logger.error("Error en el proceso del job: %s\n%s", job_id, traceback_str)

        finally:
            db.session.remove()
