from app.domain.ig_format import IGFormat
from app.domain.models.File import ExcelFile
from app.domain.ig_reader_validator import IGHeaderValidator
from app.shared.string_utils import normalize

class IGValidator:

    def __init__(self, format: IGFormat):
        self.format = format
        self.header_validator = IGHeaderValidator(format)

    def _validate(self, sheet) -> bool:
        count = 0

        for row in sheet.iter_rows(min_row=1, max_col=12, max_row=20, values_only=True):
            normalized_row = [
                normalize("" if cell is None else str(cell))
                for cell in row
            ]

            found = [w for w in self.format.metadata_required if w in normalized_row]
            count += len(found)

        return count == len(self.format.metadata_required)
    
    def get_valid_sheets(self, file: ExcelFile):
        workbook = file.get_workbook()

        valid_sheets = {}

        for name in workbook.sheetnames:
            if name in {"cat", "TA"}:
                continue

            sheet = workbook[name]

            metadata_ok = self._validate(sheet)
            header_result = self.header_validator.validate(sheet)

            if metadata_ok and header_result.is_valid:
                valid_sheets[name] = header_result

        return valid_sheets