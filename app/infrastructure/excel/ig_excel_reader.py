from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.ig_detect_range_result import find_data_limit
from app.domain.models.File import ExcelFile
from app.domain.models.ig_excel_structure import SheetData
from app.shared.string_utils import normalize_row
from app.domain.models.ig_format import IGHeader


class IGExcelReader:
    def read_sheet(self, sheet, header_result):
        data_row_limit = find_data_limit(
            sheet, header_result.headers_map[IGHeader.REGISTRO])

        rows = self.iter_rows(
            sheet=sheet,
            row_start=header_result.data_row_start,
            row_end=data_row_limit
        )

        return rows

    def iter_rows(self, sheet, row_start, row_end):
        for row in sheet.iter_rows(
            min_row=row_start,
            max_row=row_end,
            values_only=True
        ):
            yield [
                normalize_row("" if cell is None else str(cell))
                for cell in row
            ]

    def get_sheet_by_name(self, sheet_name: str, file: ExcelFile, header_result):
        if not header_result.is_valid:
            raise InvalidFormat(
                f"La hoja '{sheet_name}' no cumple con el formato IG"
            )

        sheet = file.get_sheet_by_name(sheet_name)

        rows = self.read_sheet(sheet, header_result)

        sheet_data = SheetData(
            name=sheet_name,
            rows=rows,
            headers_map=header_result.headers_map,
            data_row_start=header_result.data_row_start
        )

        return sheet_data
