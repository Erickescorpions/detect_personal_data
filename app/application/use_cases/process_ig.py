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


def build_row_cells(row, cols_to_process):
    return {
        col: IGCell(data=row[col])
        for col in cols_to_process
    }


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

            relleno_amarillo = PatternFill(start_color='FFFFFF00',
                                           end_color='FFFFFF00',
                                           fill_type='solid')

            logger.info("Leyendo archivo para el job: %s", job_id)
            workbook_data = ig_reader.read_all(excel_instance)
            logger.info(
                "Terminando de leer el archivo para el job: %s", job_id)

            # creamos el area
            area = get_or_create_area(workbook_data.university_area)

            logger.info("Iniciando revision para el job: %s", job_id)
            for sheet_name in workbook_data.sheet_names:
                sheet_name = sheet_name

                logger.debug("Leyendo la hoja: %s", sheet_name)
                try:
                    sheet = ig_reader.get_sheet_by_name(
                        sheet_name, excel_instance)
                    
                except InvalidFormat as ife:
                    report.sheets.setdefault(
                        ife.sheet_name, SheetReport()).add_format_error(ife.message)
                    continue

                data_row_start = sheet.data_row_start
                headers_map = sheet.headers_map
                ubicacion_col = headers_map["UBICACION"] - 1

                comments = []
                cols_to_process = [
                    headers_map['NOMBRE DEL EXPEDIENTE'] - 1,
                    headers_map['DOCUMENTACION'] - 1,
                    headers_map['UBICACION'] - 1,
                    headers_map['OBSERVACIONES'] - 1
                ]

                logger.info("Procesando hoja: %s", sheet_name)
                logger.info("Total filas: %s", len(sheet.rows))

                for row_idx, row in enumerate(sheet.rows):
                    if row_idx % 100 == 0:
                        logger.info("Fila actual %s hoja %s", row_idx, sheet_name)

                    cells = build_row_cells(row, cols_to_process)

                    ubication_value = row[ubicacion_col]

                    if not ubication_value:
                        continue

                    parse_result: ParseResult = parser.parse(
                        ubication_value, workbook_data.catalog_areas)
                    
                    result: LocationResult = location_review.review(
                        parse_result)

                    if result.has_violation:
                        cell = cells[ubicacion_col]
                        cell.is_valid = False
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

                        cells[observation_col].suggestion_message = (
                            "Debé decir obligatoriamente:\n"
                            f"{missing_list}\n\n"
                            "Ejemplos válidos:\n"
                            "SOPORTE FISICO. 12 FOJAS\n"
                            "SOPORTE DIGITAL. 1.2MB\n"
                            "SOPORTE FISICO Y DIGITAL. 5 FOJAS, 2MB\n"
                        )

                        cells[observation_col].is_valid = False

                    name_value = row[headers_map['NOMBRE DEL EXPEDIENTE'] - 1]
                    documentation_value = row[headers_map['DOCUMENTACION'] - 1]
                    ubication_value = row[headers_map['UBICACION'] - 1]
                    observation_value = row[observation_col]

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['NOMBRE DEL EXPEDIENTE'] - 1, data_row_start)
                    review_personal_data(
                        name_value,
                        cells[headers_map['NOMBRE DEL EXPEDIENTE'] - 1],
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
                        cells[headers_map['DOCUMENTACION'] - 1],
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
                        cells[headers_map['UBICACION'] - 1],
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
                        cells[headers_map['OBSERVACIONES'] - 1],
                        report,
                        sheet_name,
                        "en las observaciones",
                        personal_data_review,
                        cell_ref
                    )

                    # agregamos los comentarios inmediatamente
                    for col_index in cols_to_process:   
                        if not cells[col_index].is_valid:
                            comments.append(
                                (row_idx + data_row_start, col_index + 1, cells[col_index].suggestion_message)
                            )

                logger.debug("Agregando comentarios")
                logger.debug("Total comentarios hoja %s: %s", sheet_name, len(comments))
                
                book = excel_instance.get_sheet_by_name(sheet_name)
                # agregamos los comentarios inmediatamente
                for row, col, message in comments:
                    try:
                        cell = book.cell(row=row, column=col)
                        cell.fill = relleno_amarillo

                        if message:
                            add_comment_to_excel(cell, message)

                    except Exception:
                        logger.error(
                            "Error agregando comentario en hoja %s fila %s col %s",
                            sheet_name,
                            row,
                            col
                        )
                        logger.error(traceback.format_exc())
                logger.debug("Terminando de agregar comentarios")


            logger.info("Terminando revision para el job: %s", job_id)
            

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
        # cachamos excepcion de bd para evitar que quede bloqueada la sesion
        except SQLAlchemyError as db_error:
            db.session.rollback()
            traceback_str = traceback.format_exc()
            logger.error(
                "Error de base de datos en el job: %s\n%s",
                job_id,
                traceback_str
            )
        except Exception as e:
            update_job(job_id, status="error")
            traceback_str = traceback.format_exc()
            logger.error(
                "Error en el proceso del job: %s\n%s",
                job_id,
                traceback_str
            )
        
        finally:
            db.session.remove()
