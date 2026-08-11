from app.application.use_cases.process_sheet import process_sheet
from app.domain.exceptions.invalid_format import InvalidFormat
from app.domain.models.validation_report import Report
from app.infrastructure.persistence.area_store import (
    get_or_create_area,
    update_area_sent_info,
)
from app.domain.services.personal_data_review_service import PersonalDataReviewService
from app.domain.services.location_review_service import LocationReviewService
from app.domain.ig.validators.location_validator import LocationValidator
from app.domain.ig.validators.observation_validator import ObservationValidator
from app.domain.ig.validators.personal_data_validator import PersonalDataValidator
from app.extensions import db
from app.domain.ig.analyzers.ig_excel_analyzer import IGExcelAnalyzer
from app.infrastructure.excel.excel_reader import ExcelReader
from app.infrastructure.excel.excel_loader import load_workbooks
from app.infrastructure.persistence.job_store import update_job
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


def build_validators():
    location_validator = LocationValidator(LocationReviewService())
    personal_data_validator = PersonalDataValidator(PersonalDataReviewService(PDD2()))
    observation_validator = ObservationValidator()

    return (
        location_validator,
        personal_data_validator,
        observation_validator,
    )


def process_ig(app, job_id, file_path, filename, temp_folder):

    with app.app_context():
        try:
            logger.info("Iniciando proceso para el job: %s", job_id)

            excel_instance, excel_instance_w = load_workbooks(file_path)
            excel_analysis = analyze_ig(excel_instance)
            area = resolve_university_area(excel_analysis.data.university_area)
            validators = build_validators()

            relleno_amarillo = PatternFill(
                start_color="FFFFFF00", end_color="FFFFFF00", fill_type="solid"
            )

            ig_reader = ExcelReader()

            for i, sheet_name in enumerate(excel_analysis.data.sheet_names):
                sheet_analysis = excel_analysis.sheets_analysis[sheet_name]
                sheet_data = excel_analysis.data
                process_sheet(
                    sheet_analysis,
                    sheet_data.catalog_areas,
                    sheet_name,
                    i,
                    validators,
                    job_id,
                    excel_instance,
                    excel_instance_w,
                    ig_reader,
                    area,
                    relleno_amarillo,
                )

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
