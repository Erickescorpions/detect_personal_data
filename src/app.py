from flask import Flask, render_template
from IgExcelReader import IgExcelReader
from Sanitizer import Sanitizer
from PersonalDataDetector import PersonalDataDetector
import os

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

from flask import request

@app.route('/ig/observaciones')
def ig_observaciones():
    # obtenemos el nombre de la hoja que queremos ver
    req_sheet_idx = request.args.get('sheet', default=0, type=int)
    
    # obtenemos los nombres de las hojas
    sheet_names = IgExcelReader.get_sheet_names(EXCEL_PATH)

    if req_sheet_idx == None or req_sheet_idx < 0 or req_sheet_idx >= len(sheet_names):
        req_sheet_idx = 0

    # obtenemos la info de la hoja
    dataframe = IgExcelReader.read_per_sheet(EXCEL_PATH, sheet_names[req_sheet_idx])
    cleaned_dataframe = Sanitizer.clean_data(dataframe)
    detector = PersonalDataDetector()
    pins = detector.detect_personal_data(cleaned_dataframe)

    # preparamos los datos para la plantilla
    data = {
        'title': 'IG Observaciones',
        'sheets': sheet_names,
        'selected_sheet': req_sheet_idx,
        'info': cleaned_dataframe.to_dict(orient='records'),
        'pins': pins
    }

    return render_template('ig_observaciones.html', data=data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)