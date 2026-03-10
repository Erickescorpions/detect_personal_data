from app.domain.detectors.personal_data_detector import PersonalDataDetector
from app.domain.ig_format import IGFormat
from app.domain.models.File import ExcelFile
from app.domain.models.ig_cell import IGCell
from app.domain.models.ig_parsing import ParseResult
from app.domain.models.validation_report import ValidationReport, ReportItem, SheetReport
from app.domain.parsing.Parser import Parser
from app.domain.services.area_service import get_or_create_area, update_area_sent_info
from app.domain.services.observations_review import observations_review
from app.domain.services.personal_data_review import PersonalDataReviewService
from app.domain.services.review_location import ReviewLocation, LocationResult
from app.extensions import db
from app.infrastructure.excel.add_comment_to_excel import add_comment_to_excel
from app.infrastructure.excel.ig_excel_reader import IGExcelReader
from app.infrastructure.persistence.job_store import update_job
from app.shared.excel_utils import build_cell_reference
from dataclasses import asdict
from openpyxl.styles import PatternFill
from sqlalchemy.exc import SQLAlchemyError
import os
import traceback
from app.domain.exceptions.InvalidFormat import InvalidFormat

import logging
logger = logging.getLogger(__name__)


def build_row_cells(row):
    cells = {}

    for col_idx, value in enumerate(row):
        cells[col_idx] = IGCell(data=value)

    return cells


def review_personal_data(value, cell, report, sheet_name, label, review_service, cell_ref):

    result = review_service.review(value)

    if not result["has_personal_data"]:
        return

    cell.suggestion_message = "\n".join(result["comments"])
    cell.is_valid = False

    report.add(
        sheet_name,
        "datos_personales",
        ReportItem(
            cell=cell_ref["cell"],
            row=cell_ref["row"],
            column=cell_ref["column"],
            message=f"Datos personales detectados {label}"
        )
    )


def process_ig(app, job_id, file_path, filename, temp_folder):

    with app.app_context():
        try:
            logger.info("Iniciando proceso para el job: %s", job_id)

            all_info = {}
            excel_instance = ExcelFile(file_path)
            excel_instance.load_workbook()
            ig_format = IGFormat()
            ig_reader = IGExcelReader(ig_format)
            personal_data_detector = PersonalDataDetector()
            personal_data_review = PersonalDataReviewService(
                personal_data_detector)
            # Detectamos violaciones (cualquier tipo)
            parser = Parser()
            location_review = ReviewLocation()
            report = ValidationReport()

            logger.info("Leyendo archivo para el job: %s", job_id)
            workbook_data = ig_reader.read_all(excel_instance)
            logger.info(
                "Terminando de leer el archivo para el job: %s", job_id)

            # creamos el area
            area = get_or_create_area(workbook_data.university_area)

            logger.info("Iniciando revision para el job: %s", job_id)
            for sheet_name in workbook_data.sheet_names:

                info: dict[int, dict[int, IGCell]] = {}
                sheet_name = sheet_name

                try:
                    sheet = ig_reader.get_sheet_by_name(sheet_name, excel_instance)
                except InvalidFormat as ife:
                    report.sheets.setdefault(
                        ife.sheet_name, SheetReport()).add_format_error(ife.message)
                    continue

                data_row_start = sheet.data_row_start
                headers_map = sheet.headers_map
                ubicacion_col = headers_map["UBICACION"] - 1

                for row_idx, row in enumerate(sheet.rows):

                    info[row_idx] = build_row_cells(row)

                    ubication_value = row[ubicacion_col]

                    if not ubication_value:
                        continue

                    parse_result: ParseResult = parser.parse(
                        ubication_value, workbook_data.catalog_areas)

                    result: LocationResult = location_review.review(
                        parse_result)

                    if result.has_violation:
                        cell = info[row_idx][ubicacion_col]
                        cell.has_specific_location = True
                        cell.suggestion_message = result.suggestion_message

                        cell_ref = build_cell_reference(
                            row_idx, ubicacion_col, data_row_start)

                        report.add(
                            sheet_name,
                            "ubicacion_especifica",
                            ReportItem(
                                cell=cell_ref["cell"],
                                row=cell_ref["row"],
                                column=cell_ref["column"],
                                message="Ubicación específica encontrada"
                            )
                        )

                    observation_col = headers_map['OBSERVACIONES'] - 1

                    # obtenemos los valores
                    observations_value = row[headers_map["OBSERVACIONES"] - 1]
                    date_end_value = row[headers_map["CIERRE"] - 1]

                    # aqui tiene que hacer la revision de fecha
                    observation_review = observations_review(
                        observations_value,
                        date_end_value,
                        parse_result.supports
                    )

                    if observation_review.errors:
                        missing_list = "\n".join(
                            f"- {e}" for e in observation_review.errors
                        )

                        info[row_idx][observation_col].suggestion_message = (
                            "Debé decir obligatoriamente:\n"
                            f"{missing_list}\n\n"
                            "Ejemplos válidos:\n"
                            "SOPORTE FISICO. 12 FOJAS\n"
                            "SOPORTE DIGITAL. 1.2MB\n"
                            "SOPORTE FISICO Y DIGITAL. 5 FOJAS, 2MB\n"
                        )

                        info[row_idx][observation_col].is_valid = False

                    name_value = row[headers_map['NOMBRE DEL EXPEDIENTE'] - 1]
                    documentation_value = row[headers_map['DOCUMENTACION'] - 1]
                    ubication_value = row[headers_map['UBICACION'] - 1]
                    observation_value = row[observation_col]

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['NOMBRE DEL EXPEDIENTE'] - 1, data_row_start)
                    review_personal_data(
                        name_value,
                        info[row_idx][headers_map['NOMBRE DEL EXPEDIENTE'] - 1],
                        report,
                        sheet_name,
                        "el nombre del expediente",
                        personal_data_review,
                        cell_ref
                    )

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['DOCUMENTACION'] - 1, data_row_start)
                    review_personal_data(
                        documentation_value,
                        info[row_idx][headers_map['DOCUMENTACION'] - 1],
                        report,
                        sheet_name,
                        "en la documentacion",
                        personal_data_review,
                        cell_ref
                    )

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['UBICACION'] - 1, data_row_start)
                    review_personal_data(
                        ubication_value,
                        info[row_idx][headers_map['UBICACION'] - 1],
                        report,
                        sheet_name,
                        "en la ubicación",
                        personal_data_review,
                        cell_ref
                    )

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['OBSERVACIONES'] - 1, data_row_start)
                    review_personal_data(
                        observation_value,
                        info[row_idx][headers_map['OBSERVACIONES'] - 1],
                        report,
                        sheet_name,
                        "en las observaciones",
                        personal_data_review,
                        cell_ref
                    )

                all_info[sheet_name] = {
                    "info": info,
                    "headers_map": headers_map,
                    "data_row_start": data_row_start
                }
            logger.info("Terminando revision para el job: %s", job_id)
            logger.info("Colocando comentarios para el job: %s", job_id)
            # marcamos el excel
            relleno_amarillo = PatternFill(start_color='FFFFFF00',
                                           end_color='FFFFFF00',
                                           fill_type='solid')

            for sheet_name in workbook_data.sheet_names:
                if sheet_name not in all_info:
                    continue

                sheet_data = all_info[sheet_name]
                info = sheet_data["info"]
                headers_map = sheet_data["headers_map"]
                ubicacion_col = headers_map['UBICACION'] - 1
                observation_col = headers_map['OBSERVACIONES'] - 1
                name_col = headers_map['NOMBRE DEL EXPEDIENTE'] - 1
                documentation_col = headers_map['DOCUMENTACION'] - 1
                data_row_start = sheet_data["data_row_start"]
                book = excel_instance.get_sheet_by_name(sheet_name)

                for row_idx, row in info.items():
                    location: IGCell | None = row.get(ubicacion_col)

                    if location:
                        cell = book.cell(
                            row=row_idx + data_row_start, column=ubicacion_col+1)

                        if location.has_specific_location:
                            cell.fill = relleno_amarillo

                        if location.suggestion_message:
                            add_comment_to_excel(
                                cell, location.suggestion_message)

                    observation: IGCell | None = row.get(observation_col)
                    if observation:
                        cell = book.cell(row=row_idx + data_row_start,
                                         column=observation_col+1)

                        if not observation.is_valid:
                            cell.fill = relleno_amarillo

                            if not observation.is_valid:
                                add_comment_to_excel(
                                    cell, observation.suggestion_message)

                    name_cell: IGCell | None = row.get(name_col)
                    if name_cell:
                        cell = book.cell(row=row_idx + data_row_start,
                                         column=name_col+1)

                        if not name_cell.is_valid:
                            cell.fill = relleno_amarillo

                            if name_cell.suggestion_message:
                                add_comment_to_excel(
                                    cell, name_cell.suggestion_message)

                    documentation_cell: IGCell | None = row.get(
                        documentation_col)
                    if documentation_cell:
                        cell = book.cell(row=row_idx + data_row_start,
                                         column=documentation_col+1)

                        if not documentation_cell.is_valid:
                            cell.fill = relleno_amarillo

                            if documentation_cell.suggestion_message:
                                add_comment_to_excel(
                                    cell, documentation_cell.suggestion_message)

            logger.info("Comentarios puestos para el job: %s", job_id)

            file_path_output = os.path.join(
                temp_folder, 'analizado_' + filename)
            excel_instance.save_workbook(file_path_output)

            logger.info("Actualizando registro para el job: %s", job_id)
            update_area_sent_info(area.id)
            update_job(
                job_id,
                status="done",
                output_path=file_path_output,
                report=asdict(report),
                area_id=area.id
            )
            logger.info(
                "Terminando actualizacion de registro para el job: %s", job_id)
            logger.info("Proceso terminado para el job: %s", job_id)

        except Exception as e:
            update_job(job_id, status="error")
            traceback_str = traceback.format_exc()
            logger.error(
                "Error en el proceso del job: %s\n%s",
                job_id,
                traceback_str
            )
        # cachamos excepcion de bd para evitar que quede bloqueada la sesion
        except SQLAlchemyError as db_error:
            db.session.rollback()
            traceback_str = traceback.format_exc()
            logger.error(
                "Error de base de datos en el job: %s\n%s",
                job_id,
                traceback_str
            )
        finally:
            db.session.remove()
