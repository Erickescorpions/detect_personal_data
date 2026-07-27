from openpyxl.worksheet.worksheet import Worksheet
from .ig_header_validation_result import HeaderAnalyzerResult
from ...domain.models.ig_format import IGFormat
from app.shared.string_utils import normalize

class IGHeaderAnalyzer:

    def __init__(self, format: IGFormat):
        self.format = format

    def validate(self, sheet: Worksheet) -> HeaderAnalyzerResult:

        header_row_index = self._find_header_row(sheet)

        if header_row_index == -1:
            return HeaderAnalyzerResult(False, {}, 0)

        headers_map = self._map_headers(sheet, header_row_index)

        is_valid = len(headers_map) == len(self.format.required_headers)

        data_row_start = header_row_index + 2

        return HeaderAnalyzerResult(
            is_valid=is_valid,
            headers_map=headers_map,
            data_row_start=data_row_start
        )

    def _find_header_row(self, sheet: Worksheet) -> int:

        first_required = normalize(self.format.required_headers[0])

        for index, row in enumerate(
            sheet.iter_rows(min_row=1, max_row=20,
                            max_col=40, values_only=True),
            start=1
        ):
            for cell in row:
                if normalize(cell) == first_required:
                    return index

        return -1

    def _map_headers(self, sheet: Worksheet, header_row_index: int) -> dict[str, int]:
        row_main = [
            normalize(cell.value)
            for cell in sheet[header_row_index]
        ]

        row_sub = [
            normalize(cell.value)
            for cell in sheet[header_row_index + 1]
        ]

        headers_map = {}

        for required in self.format.required_headers:

            required_norm = normalize(required)

            for col_idx in range(len(row_main)):

                main_val = row_main[col_idx]
                sub_val = row_sub[col_idx] if col_idx < len(row_sub) else ""

                if required_norm in self.format.subheaders:
                    if sub_val == required_norm:
                        headers_map[required_norm] = col_idx + 1
                        break
                else:
                    if main_val == required_norm:
                        headers_map[required_norm] = col_idx + 1
                        break

        return headers_map
