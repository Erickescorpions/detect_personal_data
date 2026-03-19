import objgraph
import gc
from app.domain.detectors.personal_data_detector import PersonalDataDetector
from app.domain.ig_format import IGFormat
from app.domain.models.File import ExcelFile
from app.domain.models.ig_cell import IGCell
from app.domain.models.ig_parsing import ParseResult
from app.domain.models.validation_report import ReportItem, SheetReport
from app.domain.parsing.Parser import Parser
from app.domain.services.area_service import get_or_create_area, update_area_sent_info, get_or_create_area_producer
from app.domain.services.analysis_sheet_service import create_analysis_sheet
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
from app.shared.memory import log_mem
from app.domain.validators.ig_validator import IGValidator


import logging
logger = logging.getLogger(__name__)


def build_row_cells(row, cols_to_process):
    return {
        col: IGCell()
        for col in cols_to_process
    }

def append_message(cell, message):
    if not message:
        return

    if cell.suggestion_message:
        cell.suggestion_message += "\n- " + message
    else:
        cell.suggestion_message = f"- {message}"


def review_personal_data(value, cell, sheet_report, review_service, cell_ref):

    result = review_service.review(value)

    if not result["has_personal_data"]:
        return

    suggestion_message = "\n".join(result["comments"])

    append_message(cell, suggestion_message)
    cell.is_valid = False

    sheet_report.add(
        "datos_personales",
        ReportItem(
            cell=cell_ref["cell"],
            row=cell_ref["row"],
            column=cell_ref["column"],
            message=suggestion_message
        )
    )


def process_ig(app, job_id, file_path, filename, temp_folder):

    with app.app_context():
        try:
            logger.info("Iniciando proceso para el job: %s", job_id)

            excel_instance = ExcelFile(file_path)
            excel_instance.load_workbook(read_only=True)

            excel_instance_w = ExcelFile(file_path)
            excel_instance_w.load_workbook()

            ig_format = IGFormat()
            ig_reader = IGExcelReader()
            personal_data_detector = PersonalDataDetector()
            personal_data_review = PersonalDataReviewService(
                personal_data_detector)
            # Detectamos violaciones (cualquier tipo)
            parser = Parser()
            location_review = ReviewLocation()

            relleno_amarillo = PatternFill(start_color='FFFFFF00',
                                           end_color='FFFFFF00',
                                           fill_type='solid')

            validator = IGValidator(ig_format)
            valid_sheets = validator.get_valid_sheets(excel_instance)

            if not valid_sheets:
                raise InvalidFormat(
                    "El archivo no contiene ninguna hoja válida con formato del Inventario General"
                )
            
            workbook_data = ig_reader.read_all(excel_instance, list(valid_sheets.keys()))
            catalog_map = {
                area["sheet"]: area
                for area in workbook_data.catalog_areas
            }
            area_names = \
                [a["name"] for a in workbook_data.catalog_areas if a["name"]]



            # creamos el area
            area = get_or_create_area(workbook_data.university_area)

            for i, sheet_name in enumerate(workbook_data.sheet_names):
                sheet_name = sheet_name

                # reporte por hoja
                sheet_report = SheetReport()
                # nombre del area actual
                area_info = catalog_map.get(sheet_name)

                if not area_info['name']:
                    sheet_report.add_format_error(
                        f"No se encontró el nombre del área productora en la hoja '{sheet_name}'. "
                        "Verifique que el campo 'ÁREA PRODUCTORA' esté presente y correctamente llenado."
                    )

                if not area_info['clave']:
                    sheet_report.add_format_error(
                        f"No se encontró la clave del área productora en la hoja '{sheet_name}'. "
                        "Verifique que el campo 'CLAVE DEL ÁREA PRODUCTORA' esté presente y correctamente llenado."
                    )

                # log_mem(f"inicio hoja {sheet_name}")
                try:
                    header_result = valid_sheets[sheet_name]
                    sheet = ig_reader.get_sheet_by_name(
                        sheet_name, excel_instance, header_result)
                    
                    area_producer = get_or_create_area_producer(
                        area_info, area.id)

                except InvalidFormat as ife:
                    sheet_report.add_format_error(ife.message)
                    continue

                data_row_start = sheet.data_row_start
                headers_map = sheet.headers_map
                ubicacion_col = headers_map["UBICACION"] - 1

                changes = []
                cols_to_process = [
                    headers_map['NOMBRE DEL EXPEDIENTE'] - 1,
                    headers_map['DOCUMENTACION'] - 1,
                    headers_map['UBICACION'] - 1,
                    headers_map['OBSERVACIONES'] - 1
                ]

                for row_idx, row in enumerate(sheet.rows):
                    # if row_idx % 100 == 0:
                    #     log_mem(f"fila {row_idx}")
                    #     logger.info("Fila actual %s hoja %s",
                    #                 row_idx, sheet_name)

                    #     gc.collect()
                    #     objgraph.show_growth(limit=10)

                    cells = build_row_cells(row, cols_to_process)

                    ubication_value = row[ubicacion_col]

                    if not ubication_value:
                        continue
                    
                    messages = []

                    parse_result: ParseResult = parser.parse(
                        ubication_value, area_names)
                    
                    if parse_result.errors:
                       messages.extend(parse_result.errors)

                    result: LocationResult = location_review.review(
                        parse_result)

                    if result.has_violation:
                        messages.append(result.suggestion_message)

                    if messages:
                        final_message = "\n".join(f"- {m}" for m in messages)

                        cell = cells[ubicacion_col]
                        cell.is_valid = False
                        cell.suggestion_message = final_message

                        cell_ref = build_cell_reference(
                            row_idx, ubicacion_col, data_row_start)

                        sheet_report.add(
                            "ubicacion_especifica",
                            ReportItem(
                                cell=cell_ref["cell"],
                                row=cell_ref["row"],
                                column=cell_ref["column"],
                                message=final_message
                            )
                        )

                    observation_col = headers_map['OBSERVACIONES'] - 1

                    # obtenemos los valores
                    observations_value = row[observation_col]
                    date_end_value = row[headers_map["CIERRE"] - 1]

                    # aqui tiene que hacer la revision de fecha
                    observation_review = observations_review(
                        observations_value,
                        date_end_value,
                        parse_result.supports
                    )

                    if observation_review.errors:
                        errors = observation_review.errors

                        if len(errors) == 1:
                            missing_list = errors[0]
                        else:
                            missing_list = "\n".join(f"- {e}" for e in errors)

                        cells[observation_col].suggestion_message = missing_list

                        cell_ref = build_cell_reference(
                            row_idx, observation_col, data_row_start)

                        sheet_report.add(
                            "soporte_del_expediente",
                            ReportItem(
                                cell=cell_ref["cell"],
                                row=cell_ref["row"],
                                column=cell_ref["column"],
                                message=missing_list
                            )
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
                        sheet_report,
                        personal_data_review,
                        cell_ref
                    )

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['DOCUMENTACION'] - 1, data_row_start)
                    review_personal_data(
                        documentation_value,
                        cells[headers_map['DOCUMENTACION'] - 1],
                        sheet_report,
                        personal_data_review,
                        cell_ref
                    )

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['UBICACION'] - 1, data_row_start)
                    review_personal_data(
                        ubication_value,
                        cells[headers_map['UBICACION'] - 1],
                        sheet_report,
                        personal_data_review,
                        cell_ref
                    )

                    cell_ref = build_cell_reference(
                        row_idx, headers_map['OBSERVACIONES'] - 1, data_row_start)
                    review_personal_data(
                        observation_value,
                        cells[headers_map['OBSERVACIONES'] - 1],
                        sheet_report,
                        personal_data_review,
                        cell_ref
                    )

                    # agregamos los comentarios inmediatamente
                    for col_index in cols_to_process:
                        if not cells[col_index].is_valid:
                            changes.append(
                                (
                                    row_idx + data_row_start,
                                    col_index + 1,
                                    cells[col_index].suggestion_message
                                )
                            )

                book = excel_instance_w.get_sheet_by_name(sheet_name)
                # guardando el reporte por hoja
                if not sheet_report.categorias and not sheet_report.formato:
                    create_analysis_sheet(
                        sheet_name, None, i, job_id, area_producer.id)
                else:
                    create_analysis_sheet(sheet_name, asdict(
                        sheet_report), i, job_id, area_producer.id)

                for row_excel, col_excel, message in changes:
                    cell = book.cell(row=row_excel, column=col_excel)
                    cell.fill = relleno_amarillo

                    if message:
                        add_comment_to_excel(cell, message)

            logger.info("Terminando revision para el job: %s", job_id)

            file_path_output = os.path.join(
                temp_folder, 'analizado_' + filename)
            excel_instance_w.save_workbook(file_path_output)

            update_area_sent_info(area.id)
            update_job(
                job_id,
                status="done",
                output_path=file_path_output,
                area_id=area.id
            )

            logger.info("Proceso terminado para el job: %s", job_id)
        # cachamos excepcion de bd para evitar que quede bloqueada la sesion
        except SQLAlchemyError as db_error:
            db.session.rollback()
            update_job(job_id, status="error")
            traceback_str = traceback.format_exc()
            logger.error(
                "Error de base de datos en el job: %s\n%s",
                job_id,
                traceback_str
            )

        except InvalidFormat as e:
            update_job(
                job_id,
                status="error",
                error_message=e.message,
                error_type="INVALID_FORMAT"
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
