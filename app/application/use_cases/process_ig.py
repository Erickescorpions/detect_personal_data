from app.application.use_cases.process_sheet import process_sheet
from app.domain.exceptions.invalid_format import InvalidFormat
from app.infrastructure.excel.add_comment_to_excel import add_comment_to_excel
from app.infrastructure.excel.excel_reader import ExcelReader
from app.infrastructure.persistence.area_store import (
    get_or_create_area,
    update_area_sent_info,
)
from app.domain.services.personal_data_review_service import PersonalDataReviewService
from app.domain.services.location_review_service import LocationReviewService
from app.domain.ig.validators.location_validator import LocationValidator
from app.domain.ig.validators.observation_validator import ObservationValidator
from app.domain.ig.validators.personal_data_validator import PersonalDataValidator
from app.database.extensions import db
from app.domain.ig.analyzers.ig_excel_analyzer import IGExcelAnalyzer
from app.infrastructure.excel.excel_reader import ExcelReader
from app.infrastructure.excel.excel_loader import (
    load_workbook_read,
    load_workbook_write,
)
from app.infrastructure.persistence.job_store import update_job
from openpyxl.styles import PatternFill
from sqlalchemy.exc import SQLAlchemyError
from app.domain.detectors.personal_data.personal_data_detector import (
    PersonalDataDetector as PDD2,
)
from openpyxl.cell.cell import MergedCell
from app.domain.ig.validators.codigo_clasificacion_validator import (
    CodigoClasificacionValidator,
)
from app.domain.ig.parsing.codigo_clasificacion_parser import CodigoClasificacionParser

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


def build_validators():
    location_validator = LocationValidator(LocationReviewService())
    personal_data_validator = PersonalDataValidator(PersonalDataReviewService(PDD2()))
    observation_validator = ObservationValidator()
    codigo_clasificacion_val = CodigoClasificacionValidator(CodigoClasificacionParser())

    return (
        location_validator,
        personal_data_validator,
        observation_validator,
        codigo_clasificacion_val,
    )


def process_ig(app, job_id, file_path, filename, temp_folder):

    with app.app_context():
        excel_instance = None
        excel_instance_w = None

        try:
            logger.info("Iniciando proceso para el job: %s", job_id)

            # cargamos el excel en modo lectura para analizarlo y en modo escritura para agregar comentarios
            excel_instance = load_workbook_read(file_path)

            # obtiene la informacion de identificacion de las hojas de los inventarios y los encabezados de cada hoja
            excel_analysis = analyze_ig(excel_instance)

            # obtenemos el area universitaria a la que pertenece el inventario y construimos los validadores
            area = resolve_university_area(excel_analysis.data.university_area)
            validators = build_validators()

            ig_reader = ExcelReader()
            excel_observations = {}

            catalog_areas = excel_analysis.data.catalog_areas

            for i, sheet_name in enumerate(excel_analysis.data.sheet_names):
                sheet_analysis = excel_analysis.sheets_analysis[sheet_name]

                process_sheet(
                    job_id,
                    i,
                    sheet_name,
                    sheet_analysis,
                    catalog_areas,
                    area,
                    validators,
                    excel_instance,
                    excel_observations,
                    ig_reader,
                )

            if excel_instance is not None:
                excel_instance.close()

            excel_instance_w = load_workbook_write(file_path)

            relleno_amarillo = PatternFill(
                start_color="FFFFFF00", end_color="FFFFFF00", fill_type="solid"
            )

            for sheet_name, observations_by_cell in excel_observations.items():
                book = excel_instance_w.get_sheet_by_name(sheet_name)

                for (row, col), messages in observations_by_cell.items():
                    if row == 0 or col == 0:
                        continue

                    cell = book.cell(row=row, column=col + 1)

                    if isinstance(cell, MergedCell):
                        continue

                    cell.fill = relleno_amarillo
                    add_comment_to_excel(cell, "\n\n".join(messages))

            logger.info("Terminando revision para el job: %s", job_id)

            file_path_output = os.path.join(temp_folder, "analizado_" + filename)
            excel_instance_w.save_workbook(file_path_output)

            if excel_instance_w is not None:
                excel_instance_w.close()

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
            if excel_instance is not None:
                excel_instance.close()

            if excel_instance_w is not None:
                excel_instance_w.close()
            db.session.remove()
