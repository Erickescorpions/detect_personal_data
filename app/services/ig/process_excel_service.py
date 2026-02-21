from app.domain.ig_area_catalog_extractor import IGAreaCatalogExtractor
from app.domain.ig_excel_reader import IGExcelReader
from app.domain.ig_format import IGFormat
from app.errors.InvalidFormat import InvalidFormat
from app.jobs.job_store import update_job
from app.models.File import ExcelFile
from app.models.ig_cell import IGCell
from app.Parser import Parser
from app.Sanitizer import Sanitizer
from app.services.add_comment_to_excel import add_comment_to_excel
from app.services.ig.suggestion_message import build_suggestion_message_no_support, build_suggestion_message_specific_location
from app.services.text_normalizer import normalize_text
from app.SpecificLocationDetector import SpecificLocationDetector
from openpyxl.styles import PatternFill
import os
import pandas as pd
import traceback
from app.observations_review import observations_review

from app.models.ig_parsing import ParseResult

import logging
logger = logging.getLogger(__name__)


def process_excel(job_id, file_path, filename, temp_folder):
    try:
        logger.info("Iniciando proceso para el job: %s", job_id)

        # obtenemos una instancia del archivo excel
        excel_instance = ExcelFile(file_path)
        workbook = excel_instance.get_workbook()

        ig_format = IGFormat()
        ig_reader = IGExcelReader(ig_format)

        # obtenemos los nombres de las hojas
        sheet_names = IGExcelReader.get_sheet_names(workbook)
        # obtenemos el catalogo de areas productoras
        catalog_areas = IGAreaCatalogExtractor.get_area_catalog(workbook)

        all_info = {}
        report = {}

        for sheet_name in sheet_names:
            # obtenemos la informacion de la hoja
            sheet = excel_instance.get_sheet_by_name(sheet_name)

            try:
                dataframe, headers_map, data_row_start = ig_reader.read_sheet(sheet, file_path)
            except InvalidFormat as ife:
                if report.get('formato'):
                    report['formato'].append(str(ife))
                else:
                    report['formato'] = [str(ife)]
                continue

            cleaned_dataframe = dataframe.map(normalize_text)

            info: dict[int, dict[int, IGCell]] = {}
            ubicacion_col = headers_map["UBICACION"] - 1

            # Inicializamos el diccionario info con todas las celdas del dataframe
            for row_idx, row in cleaned_dataframe.iterrows():
                info[row_idx] = {}

                for col_idx, value in row.items():
                    cell_value = "" if pd.isna(value) else str(value)

                    info[row_idx][col_idx] = IGCell(
                        data=cell_value
                    )

            # Detectamos violaciones (cualquier tipo)
            parser = Parser()
            detector = SpecificLocationDetector()

            for row_idx, row in cleaned_dataframe.iterrows():
                # Obtenemos el valor de la columna de ubicación
                value = row.iloc[ubicacion_col]
                if not value or pd.isna(value):
                    continue

                # Parseamos el texto
                parse_result: ParseResult = parser.parse(value, catalog_areas)
            
                # Verificamos cada soporte para detectar violaciones
                has_violation = False

                if not parse_result.supports:
                    # la violacion es que no se encontraron soportes
                    has_violation = True
                else:
                    for support in parse_result.supports:
                        violation = detector.check_support(support)

                        # Si encontramos cualquier violación, marcamos la celda
                        if violation is not None:
                            has_violation = True
                            break

                if has_violation == False:
                    # Verificamos en el texto que no tiene soporte
                    for analysis_fragments in parse_result.analysis_fragments:
                        violation = detector.check_fragment(analysis_fragments)

                        # Si encontramos cualquier violación, marcamos la celda
                        if violation is not None:
                            has_violation = True
                            break

                if parse_result.area == None:
                    has_violation = True

                # Si hay violación, marcamos toda la celda con fondo amarillo
                if has_violation:
                    info[row_idx][ubicacion_col].has_specific_location = True

                    if not parse_result.supports:
                        info[row_idx][ubicacion_col].suggestion_message = build_suggestion_message_no_support(parse_result.area)
                    else:
                        info[row_idx][ubicacion_col].suggestion_message = build_suggestion_message_specific_location(parse_result.area, parse_result.supports)

                    if report.get('ubicacion especifica'):
                        report['ubicacion especifica'].append(
                            f'Ubicacion especifica detectada en la hoja: {sheet_name}')
                    else:
                        report['ubicacion especifica'] = [
                            f'Ubicacion especifica detectada en la hoja: {sheet_name}']
                        
                observation_col = headers_map['OBSERVACIONES'] - 1
                # aqui tiene que hacer la revision de fecha
                observation_review = observations_review(row, headers_map, parse_result.supports)

                if not observation_review.is_valid:
                    missing_support = not observation_review.has_support_type
                    missing_size = not observation_review.has_size_specification

                    if missing_support and missing_size:
                        info[row_idx][observation_col].suggestion_message = (
                            "Se deberá especificar el o los tipos de soporte y el tamaño del expediente, según corresponda:\n"
                            "Ejm. SOPORTE FISICO y/ó SOPORTE DIGITAL y/ó SOPORTE ELECTRONICO.\n"
                            "12 FOJAS y/ó 1.2MB"
                        )
                        info[row_idx][observation_col].is_valid = False

                    elif missing_support:
                        info[row_idx][observation_col].suggestion_message = (
                            "Se deberá especificar el o los tipos de soporte, según corresponda:\n"
                            "Ejm. SOPORTE FISICO y/ó SOPORTE DIGITAL y/ó SOPORTE ELECTRONICO"
                        )
                        info[row_idx][observation_col].is_valid = False

                    elif missing_size:
                        info[row_idx][observation_col].suggestion_message = (
                            "Se deberá especificar el tamaño del expediente, según corresponda:\n"
                            "Ejm. 12 FOJAS y/ó 1.2MB"
                        )
                        info[row_idx][observation_col].is_valid = False

            all_info[sheet_name] = {
                "info": info,
                "headers_map": headers_map,
                "data_row_start": data_row_start
            }

        # marcamos el excel
        relleno_amarillo = PatternFill(start_color='FFFFFF00',
                                       end_color='FFFFFF00',
                                       fill_type='solid')

        for sheet_name in sheet_names:
            if sheet_name not in all_info:
                continue

            sheet_data = all_info[sheet_name]
            info = sheet_data["info"]
            headers_map = sheet_data["headers_map"]
            ubicacion_col = headers_map['UBICACION'] - 1
            observation_col = headers_map['OBSERVACIONES'] - 1
            data_row_start = sheet_data["data_row_start"]
            book = excel_instance.get_sheet_by_name(sheet_name)

            for row_idx, row in info.items():
                location: IGCell | None = row.get(ubicacion_col)

                if location:
                    cell = book.cell(row=row_idx + data_row_start, column=ubicacion_col+1)

                    if location.has_specific_location:
                        cell.fill = relleno_amarillo

                    if location.suggestion_message:
                        add_comment_to_excel(cell, location.suggestion_message)

                observation: IGCell | None = row.get(observation_col)
                if observation:
                    cell = book.cell(row=row_idx + data_row_start, column=observation_col+1)

                    if not observation.is_valid:
                        cell.fill = relleno_amarillo

                        if not observation.is_valid:
                            add_comment_to_excel(cell, observation.suggestion_message)



        file_path_output = os.path.join(
            temp_folder, 'analizado_' + filename)
        excel_instance.save_workbook(file_path_output)

        update_job(job_id, status="done",
                   output=file_path_output, report=report)
        logger.info("Proceso terminado para el job: %s", job_id)

    except Exception as e:
        update_job(job_id, status="error", error=str(e))
        traceback_str = traceback.format_exc()
        logger.error(
            "Error en el proceso del job: %s\n%s",
            job_id,
            traceback_str
        )
