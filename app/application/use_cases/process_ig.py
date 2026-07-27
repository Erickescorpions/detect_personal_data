from app.application.services.apply_issues import apply_issues
from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.models.ig_format import IGHeader
from app.domain.models.File import ExcelFile
from app.domain.models.ig_cell import IGCell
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
from app.infrastructure.excel.ig_excel_reader import IGExcelReader
from app.infrastructure.persistence.job_store import update_job
from app.shared.excel_utils import append_message
from dataclasses import asdict
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill
from sqlalchemy.exc import SQLAlchemyError
import os
import traceback

from app.domain.detectors.personal_data.personal_data_detector import (
    PersonalDataDetector as PDD2,
)

import logging

logger = logging.getLogger(__name__)


def build_row_cells(row, cols_to_process):
    return {col_index: IGCell() for _, col_index in cols_to_process.items()}


def is_empty_row(row, cols_to_process):

    for _, col_index in cols_to_process.items():

        value = row[col_index]

        if value is None:
            continue

        if str(value).strip():
            return False

    return True


import re


def is_year_separator(row):

    values = []

    for col_index in range(10):

        value = row[col_index]

        if value is None:
            continue

        value = str(value).strip()

        if value:
            values.append(value)

    # Debe existir un único valor no vacío
    if len(values) != 1:
        return False

    # 2024, 2025, 2026, etc.
    return bool(re.fullmatch(r"(19|20)\d{2}", values[0]))


def process_ig(app, job_id, file_path, filename, temp_folder):

    with app.app_context():
        try:
            logger.info("Iniciando proceso para el job: %s", job_id)

            excel_instance = ExcelFile(file_path)
            excel_instance.load_workbook(read_only=True)
            excel_analyzer = IGExcelAnalyzer()
            excel_analysis = excel_analyzer.analyze(excel_instance)
            workbook_data = excel_analysis.data

            # creamos el area
            area = get_or_create_area(workbook_data.university_area)

            # instancia para escribir
            excel_instance_w = ExcelFile(file_path)
            excel_instance_w.load_workbook()

            ig_reader = IGExcelReader()

            # Detectamos violaciones (cualquier tipo)
            parser = Parser()
            location_validator = LocationValidator(parser, LocationReviewService())
            # personal_data_validator = PersonalDataValidator(
            #     PersonalDataReviewService(PersonalDataDetector()))
            personal_data_validator = PersonalDataValidator(
                PersonalDataReviewService(PDD2())
            )
            observation_validator = ObservationValidator()
            relleno_amarillo = PatternFill(
                start_color="FFFFFF00", end_color="FFFFFF00", fill_type="solid"
            )

            for i, sheet_name in enumerate(workbook_data.sheet_names):
                # reporte por hoja
                sheet_report = SheetReport()

                # -------------------------------------------------------------------
                # -------------    VALIDACION DE METADATOS       --------------------
                # -------------------------------------------------------------------
                # nombre del area actual
                area_info = workbook_data.catalog_areas.find_area(sheet_name)

                if area_info.name == "":
                    sheet_report.add_format_error(
                        f"No se encontró el nombre del área productora en la hoja '{sheet_name}'."
                        "Verifique que el campo 'ÁREA PRODUCTORA' esté presente y correctamente llenado."
                    )

                if area_info.clave == "":
                    sheet_report.add_format_error(
                        f"No se encontró la clave del área productora en la hoja '{sheet_name}'. "
                        "Verifique que el campo 'CLAVE DEL ÁREA PRODUCTORA' esté presente y correctamente llenado."
                    )

                # -------------------------------------------------------------------
                # -------------  REGISTRO DE AREA PRODUCTORA EN BD ------------------
                # -------------------------------------------------------------------
                area_producer = get_or_create_area_producer(area_info, area.id)
                changes = []

                try:
                    headers = excel_analysis.sheets_analysis[sheet_name].headers
                    sheet = ig_reader.get_sheet_by_name(
                        sheet_name, excel_instance, headers
                    )

                    data_row_start = sheet.data_row_start
                    headers_map = sheet.headers_map

                    cols_to_process = {
                        IGHeader.EXPEDIENTE: headers_map[IGHeader.EXPEDIENTE] - 1,
                        IGHeader.DOCUMENTACION: headers_map[IGHeader.DOCUMENTACION] - 1,
                        IGHeader.UBICACION: headers_map[IGHeader.UBICACION] - 1,
                        IGHeader.OBSERVACIONES: headers_map[IGHeader.OBSERVACIONES] - 1,
                        IGHeader.CIERRE: headers_map[IGHeader.CIERRE] - 1,
                    }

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
                            workbook_data.catalog_areas.get_area_names(),
                        )

                        apply_issues(
                            issues, cells, sheet_report, data_row_start, append_message
                        )

                        issues = observation_validator.validate(
                            context, parse_result.supports
                        )

                        apply_issues(
                            issues, cells, sheet_report, data_row_start, append_message
                        )

                        issues = personal_data_validator.validate(context)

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

                except InvalidFormat as ife:
                    sheet_report.add_format_error(ife.message)
                    logger.error(
                        "Error de formato en la hoja '%s' del job: %s\n%s",
                        sheet_name,
                        job_id,
                        ife.message,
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
