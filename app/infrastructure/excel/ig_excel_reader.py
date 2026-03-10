from ...domain.ig_detect_range_result import find_data_limit
from ...domain.ig_format import IGFormat
from ...domain.ig_reader_validator import IGHeaderValidator
from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.ig_area_catalog_extractor import IGAreaCatalogExtractor
from app.domain.ig_format import IGFormat
from app.domain.models.File import ExcelFile
from app.domain.models.ig_excel_structure import WorkbookData, SheetData, SheetError
from app.shared.string_utils import normalize
import openpyxl as px
import pandas as pd


import logging
logger = logging.getLogger(__name__)


class IGExcelReader:

    def __init__(self, format: IGFormat):
        self.format = format
        self.validator = IGHeaderValidator(format)

    def read_sheet(self, sheet):
        result = self.validator.validate(sheet)
        if not result.is_valid:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no cumple con el formato IG"
            )

        data_row_limit = find_data_limit(sheet)

        rows = self._extract_rows(
            sheet=sheet,
            row_start=result.data_row_start,
            row_end=data_row_limit
        )

        return rows, result.headers_map, result.data_row_start

    def _extract_rows(self, sheet, row_start, row_end):
        rows = []

        for row in sheet.iter_rows(
            min_row=row_start,
            max_row=row_end,
            values_only=True
        ):
            rows.append([
                normalize("" if cell is None else str(cell))
                for cell in row
            ])

        if not rows:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no contiene datos válidos"
            )

        return rows

    @staticmethod
    def get_sheet_names(workbook: px.Workbook) -> list[str]:
        return [
            name for name in workbook.sheetnames
            if name not in {"cat", "TA"}
        ]
    

    def get_sheet_by_name(self, sheet_name: str, file: ExcelFile):
        sheet = file.get_sheet_by_name(sheet_name)
        
        rows, headers_map, data_row_start = self.read_sheet(sheet)
        
        sheet_data = SheetData(
            name=sheet_name,
            rows=rows,
            headers_map=headers_map,
            data_row_start=data_row_start
        )

        return sheet_data            
            

    def read_all(self, file: ExcelFile) -> WorkbookData:
        workbook = file.get_workbook()
        sheet_names = self.get_sheet_names(workbook)
        university_area_name = IGAreaCatalogExtractor.extract_university_area_name(workbook)
        catalog_areas = IGAreaCatalogExtractor.get_area_catalog(workbook)

        sheets_data = []
        format_errors = []

        # for name in sheet_names:
        #     sheet = file.get_sheet_by_name(name)
        #     try:
        #         rows, headers_map, data_row_start = self.read_sheet(
        #             sheet, file.file_path
        #        )
                
        #         sheet_data = SheetData(
        #             name=name,
        #             rows=rows,
        #             headers_map=headers_map,
        #             data_row_start=data_row_start
        #         )

        #         sheets_data.append(sheet_data)
        #     except InvalidFormat as ife:
        #         format_errors.append(
        #             SheetError(
        #                 sheet_name=name,
        #                 message=str(ife)
        #             )
        #         )
        #         continue

        return WorkbookData(
            sheets=sheets_data,
            university_area=university_area_name,
            sheet_names=sheet_names,
            catalog_areas=catalog_areas,
            format_errors=format_errors
        )
