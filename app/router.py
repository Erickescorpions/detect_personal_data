from flask import request, abort, jsonify
from flask import render_template, Blueprint
from .IgExcelReader import IgExcelReader
from .Sanitizer import Sanitizer
from .PersonalDataDetector import PersonalDataDetector
import os
import pandas as pd
from .Parser import Parser
from .SpecificLocationDetector import SpecificLocationDetector, Violation
from .domain.observation_mapper import build_observations
from .tokens import VALID_SUPPORTS_KEYWORDS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CUAED_482_IG_2025_4o_trim.xlsm')
#EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CUAED_482_IG_2025_4o_trim.xlsm')
#EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CIALC_21105_IG_2025_4o_trim.xlsm')
# EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CL_616_IG_2025_1er_trim.xlsm')

from sentence_transformers import SentenceTransformer, util

def initialize_model():
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return model

model = initialize_model()

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def ig_observaciones():
    # obtenemos el nombre de la hoja que queremos ver
    req_sheet_idx = request.args.get('sheet', default=0, type=int)

    # obtenemos los nombres de las hojas
    sheet_names = IgExcelReader.get_sheet_names(EXCEL_PATH)

    if req_sheet_idx == None or req_sheet_idx < 0 or req_sheet_idx >= len(sheet_names):
        req_sheet_idx = 0

    # obtenemos la info de la hoja
    dataframe = IgExcelReader.read_per_sheet(
        EXCEL_PATH, sheet_names[req_sheet_idx])

    info = {}

    if dataframe is not None:
        cleaned_dataframe = Sanitizer.clean_data(dataframe)
        detector = PersonalDataDetector()
        pins = detector.detect_personal_data(cleaned_dataframe)

        print(pins)

        for row_idx, row in cleaned_dataframe.iterrows():
            info[row_idx] = {}
            for col_idx, value in row.items():
                # Convertimos a string y manejamos NaN
                if pd.isna(value):
                    cell_value = ""
                else:
                    cell_value = str(value)

                if pins.get(row_idx) and pins[row_idx].get(col_idx):
                    if pins[row_idx][col_idx].get('personal_names'):
                        for name in pins[row_idx][col_idx]['personal_names']:
                            cell_value = cell_value.replace(
                                name,
                                f'<span style="background-color: yellow;">{name}</span>'
                            )
                    elif pins[row_idx][col_idx].get('filesystem_paths'):
                        for path in pins[row_idx][col_idx]['filesystem_paths']:
                            cell_value = cell_value.replace(
                                path,
                                f'<span style="background-color: orange;">{path}</span>'
                            )

                    elif pins[row_idx][col_idx].get('emails'):
                        for email in pins[row_idx][col_idx]['emails']:
                            cell_value = cell_value.replace(
                                email,
                                f'<span style="background-color: #e9c2ff;">{email}</span>'
                            )

                info[row_idx][col_idx] = cell_value

    # preparamos los datos para la plantilla
    data = {
        'title': 'IG Observaciones',
        'sheets': sheet_names,
        'selected_sheet': req_sheet_idx,
        'info': info,
    }

    return render_template('ig_observaciones.html', data=data)

@main_bp.route('/detecta-ubicacion-especifica')
def ubicacion_especifica():
    # obtenemos el nombre de la hoja que queremos ver
    req_sheet_idx = request.args.get('sheet', default=0, type=int)

    # obtenemos los nombres de las hojas
    sheet_names = IgExcelReader.get_sheet_names(EXCEL_PATH)
    # obtenemos la lista de areas
    catalog_areas = IgExcelReader.get_metadata_information(EXCEL_PATH)["catalog_areas"]

    if req_sheet_idx == None or req_sheet_idx < 0 or req_sheet_idx >= len(sheet_names):
        req_sheet_idx = 0

    # obtenemos la info de la hoja
    dataframe = IgExcelReader.read_per_sheet(
        EXCEL_PATH, sheet_names[req_sheet_idx])

    info = {}

    if dataframe is None:
        return "Error al leer el archivo"

    cleaned_dataframe = Sanitizer.clean_data(dataframe)
    personal_data_cols = 8

    # Inicializamos el diccionario info con todas las celdas del dataframe
    for row_idx, row in cleaned_dataframe.iterrows():
        info[row_idx] = {}
        for col_idx, value in row.items():
            # Convertimos a string y manejamos NaN
            if pd.isna(value):
                cell_value = ""
            else:
                cell_value = str(value)
            info[row_idx][col_idx] = cell_value

    # Detectamos violaciones (cualquier tipo)
    parser = Parser()
    detector = SpecificLocationDetector()

    for row_idx, row in cleaned_dataframe.iterrows():
        # Obtenemos el valor de la columna de ubicación
        value = row.get(personal_data_cols)
        if not value:
            continue

        # Parseamos el texto
        parsed_data = parser.parse(value, catalog_areas)

        # Verificamos cada soporte para detectar violaciones
        has_violation = False
        for support in parsed_data['supports']:
            violation = detector.check_support(support)
            
            # Si encontramos cualquier violación, marcamos la celda
            if violation is not None:
                has_violation = True
                break

        # Si hay violación, marcamos toda la celda con fondo amarillo
        if has_violation:
            original_value = info[row_idx][personal_data_cols]
            info[row_idx][personal_data_cols] = f'<span style="background-color: yellow;">{original_value}</span>'

    # Retornamos JSON con los datos marcados
    # Cuando tengas la plantilla, puedes cambiar esto a render_template
    return jsonify({
        'sheets': sheet_names,
        'selected_sheet': req_sheet_idx,
        'info': info,
    })

