from ...domain.ig_format import IGFormat
from ...domain.ig_reader_validator import IGHeaderValidator
from ...domain.ig_detect_range_result import find_data_limit
from app.domain.exceptions.InvalidFormat import InvalidFormat
import openpyxl as px
import pandas as pd
from app.shared.string_utils import normalize

import logging
logger = logging.getLogger(__name__)


class IGExcelReader:

    def __init__(self, format: IGFormat):
        self.format = format
        self.validator = IGHeaderValidator(format)

    def read_sheet(self, sheet, file_path):
        result = self.validator.validate(sheet)
        if not result.is_valid:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no cumple con el formato IG"
            )

        data_row_limit = find_data_limit(sheet)

        df = self._extract_dataframe(
            sheet=sheet,
            file_path=file_path,
            row_start=result.data_row_start,
            row_end=data_row_limit
        )

        return df, result.headers_map, result.data_row_start

    def _extract_dataframe(self, sheet, file_path, row_start, row_end):
        rows_count = row_end - row_start

        if rows_count <= 0:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no tiene filas válidas"
            )

        # leemos los datos de las columnas detectas en headers

        df = pd.read_excel(
            file_path,
            sheet_name=sheet.title,
            skiprows=row_start - 1,
            nrows=rows_count,
            header=None
        )

        if df.empty or df.dropna(how="all").empty:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no contiene datos válidos"
            )

        return df

    @staticmethod
    def get_sheet_names(workbook: px.Workbook) -> list[str]:
        return [
            name for name in workbook.sheetnames
            if name not in {"cat", "TA"}
        ]
