from flask import request
from flask import Flask, render_template
from IgExcelReader import IgExcelReader
from Sanitizer import Sanitizer
from PersonalDataDetector import PersonalDataDetector
import os
import pandas as pd

# creamos una aplicacion
app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, 'file', 'FD_414_IG_2024_4o_trim.xlsm')


@app.route('/')
def index():
    dataframes = IgExcelReader.read(EXCEL_PATH)
    cleaned_dataframes = {}

    for sheet, df in dataframes.items():
        cleaned_dataframes[sheet] = Sanitizer.clean_data(df)

    detector = PersonalDataDetector()
    for sheet, df in cleaned_dataframes.items():
        pins = detector.detect_personal_data(df)
        cleaned_dataframes[sheet] = {
            "dataframe": df,
            "pins": pins
        }

    data = {
        'titulo': 'Home',
        'info': cleaned_dataframes['1 SECRETARIA GENERAL']['dataframe'].to_dict(orient='records'),
        'pins': cleaned_dataframes['1 SECRETARIA GENERAL']['pins']
    }

    return render_template('index.html', data=data)


@app.route('/ig/observaciones')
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
    cleaned_dataframe = Sanitizer.clean_data(dataframe)
    detector = PersonalDataDetector()
    pins = detector.detect_personal_data(cleaned_dataframe)

    print(pins)
    highlighted = {}

    for row_idx, row in cleaned_dataframe.iterrows():
        highlighted[row_idx] = {}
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

            highlighted[row_idx][col_idx] = cell_value

    # preparamos los datos para la plantilla
    data = {
        'title': 'IG Observaciones',
        'sheets': sheet_names,
        'selected_sheet': req_sheet_idx,
        'info': highlighted,
    }

    return render_template('ig_observaciones.html', data=data)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
