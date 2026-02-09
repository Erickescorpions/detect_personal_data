from openpyxl.worksheet.worksheet import Worksheet
import openpyxl as px
import pandas as pd
import unicodedata
from app.errors.InvalidFormat import InvalidFormat

import logging
logger = logging.getLogger(__name__)


def normalize(text: str) -> str:
    text = text.strip().upper()
    text = unicodedata.normalize('NFKD', text)
    return "".join(c for c in text if not unicodedata.combining(c))


class IgExcelReader:
    EXPECTED_COLUMNS = 10
    DATA_START_ROW = 14
    DATA_END_OFFSET = 12

    @staticmethod
    def get_sheet_names(workbook: px.Workbook) -> list[str]:
        return [
            name for name in workbook.sheetnames
            if name not in {"cat", "TA"}
        ]

    @staticmethod
    def _validate_sheet_structure(sheet: Worksheet) -> None:
        if sheet.max_row < IgExcelReader.DATA_START_ROW:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no tiene filas de datos"
            )

        if sheet.max_column != IgExcelReader.EXPECTED_COLUMNS:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no tiene el número correcto de columnas"
            )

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
    def read_per_sheet(sheet: Worksheet, file_path: str) -> pd.DataFrame:
        try:
            IgExcelReader._validate_sheet_structure(sheet)

            if not IgExcelReader._sheet_has_data(sheet):
                raise InvalidFormat(
                    f"La hoja '{sheet.title}' no contiene información"
                )

            rows_count = (
                sheet.max_row
                - IgExcelReader.DATA_START_ROW
                - IgExcelReader.DATA_END_OFFSET
            )

            if rows_count <= 0:
                raise InvalidFormat(
                    f"La hoja '{sheet.title}' no tiene filas válidas"
                )

            df = pd.read_excel(
                file_path,
                sheet_name=sheet.title,
                skiprows=IgExcelReader.DATA_START_ROW,
                nrows=rows_count,
                header=None
            )

            if df.empty or df.dropna(how="all").empty:
                raise InvalidFormat(
                    f"La hoja '{sheet.title}' no contiene datos válidos"
                )

            return df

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
