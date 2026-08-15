from app.shared.string_utils import normalize_row


class ExcelReader:

    def iter_rows(self, sheet, row_start, row_end):
        for row in sheet.iter_rows(
            min_row=row_start, max_row=row_end, values_only=True
        ):
            yield [
                normalize_row(cell) if isinstance(cell, str) else cell for cell in row
            ]

    def read_sheet(self, sheet, row_start, row_end):
        rows = self.iter_rows(sheet=sheet, row_start=row_start, row_end=row_end)
        return rows
