from sentence_transformers import SentenceTransformer, util
from flask import request, abort, jsonify, current_app
from werkzeug.utils import secure_filename
from flask import render_template, Blueprint
from .IgExcelReader import IgExcelReader
from .Sanitizer import Sanitizer
from .PersonalDataDetector import PersonalDataDetector
import os
import pandas as pd
from .Parser import Parser
from .SpecificLocationDetector import SpecificLocationDetector
import openpyxl as px
from openpyxl.styles import PatternFill

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CUAED_482_IG_2025_4o_trim.xlsm')
# EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CUAED_482_IG_2025_4o_trim.xlsm')
# EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CIALC_21105_IG_2025_4o_trim.xlsm')
# EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'CL_616_IG_2025_1er_trim.xlsm')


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
    catalog_areas = IgExcelReader.get_metadata_information(EXCEL_PATH)[
        "catalog_areas"]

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
            info[row_idx][col_idx] = {
                'data': cell_value,
                'has_specific_location': False
            }

    # Detectamos violaciones (cualquier tipo)
    parser = Parser()
    detector = SpecificLocationDetector()

    for row_idx, row in cleaned_dataframe.iterrows():
        # Obtenemos el valor de la columna de ubicación
        value = row.get(personal_data_cols)
        if not value or pd.isna(value):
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
            info[row_idx][personal_data_cols]['has_specific_location'] = True

    # Retornamos JSON con los datos marcados
    # Cuando tengas la plantilla, puedes cambiar esto a render_template
    data = {
        'sheets': sheet_names,
        'selected_sheet': req_sheet_idx,
        'info': info,
    }

    return render_template('ig_specific_location.html', data=data)


@main_bp.route('/ig/ubicacion-especifica')
def specific_location_ig():
    return render_template("ig/revision.html")


ALLOWED_EXTENSIONS = ['xlsx', 'xlsm']


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@main_bp.route('/ig/analize', methods=['POST'])
def analize():

    if 'file' not in request.files:
        return jsonify({
            'error': 'No se adjunto un archivo para analizar'
        })

    file = request.files['file']
    if file.filename == '':
        return jsonify({
            'error': 'No se selecciono un archivo valido'
        })

    if not allowed_file(file.filename):
        return jsonify({
            'error': 'No es una extension valida, se requiere: ' + ", ".join(ALLOWED_EXTENSIONS)
        })

    # guardamos el archivo provisionalmente
    filename = secure_filename(file.filename)
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
    file.save(file_path)

    sheet_names = IgExcelReader.get_sheet_names(file_path)
    catalog_areas = IgExcelReader.get_metadata_information(file_path)["catalog_areas"]

    all_info = {}

    for sheet in sheet_names:
        dataframe = IgExcelReader.read_per_sheet(file_path, sheet)
        if dataframe is None:
            continue
        cleaned_dataframe = Sanitizer.clean_data(dataframe)
        info = {}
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
                info[row_idx][col_idx] = {
                    'data': cell_value,
                    'has_specific_location': False
                }

        # Detectamos violaciones (cualquier tipo)
        parser = Parser()
        detector = SpecificLocationDetector()

        for row_idx, row in cleaned_dataframe.iterrows():
            # Obtenemos el valor de la columna de ubicación
            value = row.get(personal_data_cols)
            if not value or pd.isna(value):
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

            if has_violation == False:
                # Verificamos en el texto que no tiene soporte
                for analysis_fragments in parsed_data['analysis_fragments']:
                    violation = detector.check_fragment(analysis_fragments)
                    
                    # Si encontramos cualquier violación, marcamos la celda
                    if violation is not None:
                        has_violation = True
                        break

            # Si hay violación, marcamos toda la celda con fondo amarillo
            if has_violation:
                info[row_idx][personal_data_cols]['has_specific_location'] = True

        all_info[sheet] = info

    # marcamos el excel
    relleno_amarillo = PatternFill(start_color='FFFFFF00',
                               end_color='FFFFFF00',
                               fill_type='solid')
    workbook = px.load_workbook(file_path, keep_vba=True)
    for sheet in sheet_names:
        if sheet not in all_info:
            continue
        info = all_info[sheet]
        book = workbook[sheet]
        for row_idx, row in info.items():
            location = row.get(personal_data_cols)
            if location and location.get('has_specific_location'):
                cell = book.cell(row=row_idx + 14 + 1, column=9)
                cell.fill = relleno_amarillo

    workbook.save(filename="test.xlsm")

    return jsonify({
        "message": "Ready"
    })

@main_bp.route('/home')
def home():
    return render_template('home.html')
