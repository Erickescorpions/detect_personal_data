from openpyxl.worksheet.worksheet import Worksheet
import openpyxl as px
import pandas as pd
import unicodedata
from app.errors.InvalidFormat import InvalidFormat

import logging
logger = logging.getLogger(__name__)

def normalize(text) -> str:
    if text is None:
        return ""

    text = str(text).strip().upper()
    text = unicodedata.normalize('NFKD', text)
    return "".join(
        c for c in text
        if not unicodedata.combining(c)
    )

class IgExcelReader:
    EXPECTED_COLUMNS = 10
    DATA_START_ROW = 14
    DATA_END_OFFSET = 12
    REQUIRED_HEADERS = [
        'NUMERO DE REGISTRO',
        'CODIGO DE CLASIFICACION',
        'NOMBRE DEL EXPEDIENTE',
        'DOCUMENTACION',
        'APERTURA',
        'CIERRE',
        'AT',
        'AC',
        'UBICACION',
        'OBSERVACIONES'
    ]

    @staticmethod
    def get_sheet_names(workbook: px.Workbook) -> list[str]:
        return [
            name for name in workbook.sheetnames
            if name not in {"cat", "TA"}
        ]

    @staticmethod
    def _validate_headers(sheet: Worksheet):
        index_header = -1

        for index, row in enumerate(
            sheet.iter_rows(min_row=1, max_row=20,
                            max_col=40, values_only=True),
            start=1
        ):
            for cell in row:
                if normalize(cell) == normalize(IgExcelReader.REQUIRED_HEADERS[0]):
                    index_header = index
                    break

            if index_header != -1:
                break

        if index_header == -1:
            return False, {}

        row_main = [
            normalize(cell.value)
            for cell in sheet[index_header]
        ]

        row_sub = [
            normalize(cell.value)
            for cell in sheet[index_header + 1]
        ]

        subheaders = {"APERTURA", "CIERRE", "AT", "AC"}

        found_headers = {}

        # 🔎 Buscar cada header requerido
        for required in IgExcelReader.REQUIRED_HEADERS:

            required_norm = normalize(required)
            found = False

            for col_idx in range(len(row_main)):

                main_val = row_main[col_idx]
                sub_val = row_sub[col_idx] if col_idx < len(row_sub) else ""

                if required_norm in subheaders:
                    if sub_val == required_norm:
                        found_headers[required_norm] = col_idx + 1
                        found = True
                        break
                else:
                    if main_val == required_norm:
                        found_headers[required_norm] = col_idx + 1
                        found = True
                        break

            if not found:
                print("No encontrado:", required)

        is_valid = len(found_headers) == len(IgExcelReader.REQUIRED_HEADERS)
        data_row_start = index_header + 2
        return is_valid, found_headers, data_row_start

    @staticmethod
    def _validate_sheet_structure(sheet: Worksheet):
        if sheet.max_row < IgExcelReader.DATA_START_ROW:
            return False, f"La hoja '{sheet.title}' no tiene filas de datos"

        if sheet.max_column != IgExcelReader.EXPECTED_COLUMNS:
            return False, f"La hoja '{sheet.title}' no tiene el número correcto de columnas"

        return True, ""

    @staticmethod
    def _sheet_has_data(sheet: Worksheet) -> bool:
        for row in sheet.iter_rows(
            min_row=IgExcelReader.DATA_START_ROW,
            max_col=IgExcelReader.EXPECTED_COLUMNS,
            values_only=True
        ):
            if any(cell not in (None, "", " ") for cell in row):
                return True
        return False

    @staticmethod
    def _get_headers():
        headers = [
            'NUMERO DE REGISTROS',
            'CODIGO DE CLASIFICACION',
            'NOMBRE DEL EXPEDIENTE',
            'DOCUMENTACION',
            'APERTURA',
            'CIERRE',
            'AT',
            'AC',
            'UBICACION',
            'OBSERVACIONES'
        ]

    @staticmethod
    def read_per_sheet(sheet: Worksheet, file_path: str) -> pd.DataFrame:
        try:
            is_valid, headers_map, data_row_start = IgExcelReader._validate_headers(
                sheet)
            if not is_valid:
                raise InvalidFormat(
                    "No se detectaron las columnas definidas en el formato del inventario general, favor de ingresar al sitio del aca y descargar el ultimo formato: https://www.aca.unam.mx/instrumentos/formatos.php")

            # has_valid_structure, msg_vs = IgExcelReader._validate_sheet_structure(sheet)

            if not IgExcelReader._sheet_has_data(sheet):
                raise InvalidFormat(
                    f"La hoja '{sheet.title}' no contiene información"
                )

            rows_count = (
                sheet.max_row
                - data_row_start
                - IgExcelReader.DATA_END_OFFSET
            )

            if rows_count <= 0:
                raise InvalidFormat(
                    f"La hoja '{sheet.title}' no tiene filas válidas"
                )

            # leemos los datos de las columnas detectas en headers

            df = pd.read_excel(
                file_path,
                sheet_name=sheet.title,
                skiprows=data_row_start - 1,
                nrows=rows_count,
                header=None
            )

            if df.empty or df.dropna(how="all").empty:
                raise InvalidFormat(
                    f"La hoja '{sheet.title}' no contiene datos válidos"
                )

            return df, headers_map

        except InvalidFormat:
            logger.error(
                f"Formato inválido en hoja '{sheet.title}'",
                exc_info=True
            )
            raise

        except Exception:
            logger.error(
                f"Error inesperado leyendo hoja '{sheet.title}'",
                exc_info=True
            )
            raise

    @staticmethod
    def read_per_sheet_bad_format(sheet: Worksheet, file_path: str) -> pd.DataFrame:
        pass

    @staticmethod
    def get_area_catalog(workbook: px.Workbook) -> list[str]:
        try:
            area_catalog = []

            for sheet_name in workbook.sheetnames:
                if sheet_name in {"cat", "TA"}:
                    continue

                ws = workbook[sheet_name]

                for i in range(1, 12):
                    raw_value = ws[f"A{i}"].value
                    if not raw_value:
                        continue

                    value = normalize(raw_value)

                    if value.startswith("AREA PRODUCTORA"):
                        # buscamos el valor de la columna desde la fila C
                        for j in range(0, 10):
                            letter = chr(ord('B') + j)
                            col_value = ws[f"{letter}{i}"].value
                            if col_value:
                                col_value = normalize(col_value)
                                area_catalog.append(col_value.strip())
                                break

            return area_catalog
        except Exception as e:
            print("An error occurred:", e)
