from ...domain.ig_detect_range_result import find_data_limit
from ...domain.ig_format import IGFormat
from ...domain.ig_reader_validator import IGHeaderValidator
from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.ig_area_catalog_extractor import IGAreaCatalogExtractor
from app.domain.ig_format import IGFormat
from app.domain.models.File import ExcelFile
from app.domain.models.ig_excel_structure import WorkbookData, SheetData
from app.shared.string_utils import normalize
import openpyxl as px

class IGExcelReader:

    def __init__(self, format: IGFormat):
        self.format = format
        self.validator = IGHeaderValidator(format)

    def read_sheet(self, sheet, header_result):
        if not header_result.is_valid:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no cumple con el formato IG"
            )

        data_row_limit = find_data_limit(sheet)

        rows = self.iter_rows(
            sheet=sheet,
            row_start=header_result.data_row_start,
            row_end=data_row_limit
        )

        return rows, header_result.headers_map, header_result.data_row_start

    def iter_rows(self, sheet, row_start, row_end):
        for row in sheet.iter_rows(
            min_row=row_start,
            max_row=row_end,
            values_only=True
        ):
            yield [
                normalize("" if cell is None else str(cell))
                for cell in row
            ]

    def get_sheet_by_name(self, sheet_name: str, file: ExcelFile, header_result):

        sheet = file.get_sheet_by_name(sheet_name)

        rows, headers_map, data_row_start = self.read_sheet(sheet, header_result)

        sheet_data = SheetData(
            name=sheet_name,
            rows=rows,
            headers_map=headers_map,
            data_row_start=data_row_start
        )

        return sheet_data

    def read_all(self, file: ExcelFile, sheet_names: list[str]) -> WorkbookData:

        workbook = file.get_workbook()
        university_area_name = \
            IGAreaCatalogExtractor.extract_university_area_name(workbook)
        catalog_areas = \
            IGAreaCatalogExtractor.get_area_catalog(workbook, sheet_names)

        return WorkbookData(
            university_area=university_area_name,
            sheet_names=sheet_names,
            catalog_areas=catalog_areas
        )
