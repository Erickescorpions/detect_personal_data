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
        logger.info("validando headers hoja %s", sheet.title)
        result = self.validator.validate(sheet)
        if not result.is_valid:
            raise InvalidFormat(
                f"La hoja '{sheet.title}' no cumple con el formato IG"
            )

        logger.info("buscando data_row_limit hoja %s", sheet.title)
        data_row_limit = find_data_limit(sheet)
        logger.info("buscando data_row_limit hoja %s", sheet.title)

        rows = self.iter_rows(
            sheet=sheet,
            row_start=result.data_row_start,
            row_end=data_row_limit
        )

        return rows, result.headers_map, result.data_row_start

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

        return WorkbookData(
            university_area=university_area_name,
            sheet_names=sheet_names,
            catalog_areas=catalog_areas
        )
