from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.ig_area_catalog_extractor import IGAreaCatalogExtractor
from app.infrastructure.excel.ig_header_validation_result import HeaderAnalyzerResult
from app.infrastructure.excel.ig_header_analyzer import IGHeaderAnalyzer
from app.domain.models.File import ExcelFile
from app.domain.models.ig_excel_structure import WorkbookData
from app.shared.string_utils import normalize
from dataclasses import dataclass
from typing import Dict


@dataclass
class WorkbookAnalysisResult:
    sheets_analysis: Dict[str, HeaderAnalyzerResult]
    data: WorkbookData

class IGExcelAnalyzer:

    def __init__(self, format):
        self.format = format
        self.header_analyzer = IGHeaderAnalyzer(format)

    def analyze(self, file: ExcelFile) -> WorkbookAnalysisResult:
        sheets_analysis = self._analyze_sheets(file)

        if not sheets_analysis:
            raise InvalidFormat(
                "El archivo no contiene ninguna hoja válida con formato del Inventario General"
            )

        workbook = file.get_workbook()

        data = self._extract_metadata(
            workbook,
            list(sheets_analysis.keys())
        )

        return WorkbookAnalysisResult(
            sheets_analysis=sheets_analysis,
            data=data
        )

    def _extract_metadata(self, workbook, sheet_names):
        university_area_name = \
            IGAreaCatalogExtractor.extract_university_area_name(workbook)

        catalog_areas = \
            IGAreaCatalogExtractor.get_area_catalog(workbook, sheet_names)

        return WorkbookData(
            university_area=university_area_name,
            sheet_names=sheet_names,
            catalog_areas=catalog_areas
        )
    
    def _analyze_sheets(self, file: ExcelFile):
        workbook = file.get_workbook()

        sheets_analysis = {}

        for name in workbook.sheetnames:
            if name in {"cat", "TA"}:
                continue

            sheet = workbook[name]

            metadata_ok = self._has_required_metadata(sheet)
            header_result = self.header_analyzer.validate(sheet)

            if metadata_ok and header_result.is_valid:
                sheets_analysis[name] = header_result

        return sheets_analysis

    def _has_required_metadata(self, sheet) -> bool:
        count = 0

        for row in sheet.iter_rows(
            min_row=1,
            max_col=12,
            max_row=20,
            values_only=True
        ):
            normalized_row = [
                normalize("" if cell is None else str(cell))
                for cell in row
            ]

            found = [
                w for w in self.format.metadata_required
                if w in normalized_row
            ]

            count += len(found)

        return count == len(self.format.metadata_required)
