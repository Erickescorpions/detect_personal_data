from app.domain.ig_sheet_metadata_extractor import IGSheetMetadataExtractor
from app.domain.models.workbook_analysis_result import WorkbookAnalysisResult
from app.shared.string_utils import get_most_common
from app.domain.exceptions.InvalidFormat import InvalidFormat
from app.domain.models.area_producer_catalog import (
    AreaProducerCatalog,
    AreaProducerCatalogItem,
)
from app.domain.models.ig_format import IGFormat
from app.domain.models.sheet_analysis_result import SheetAnalysisResult
from app.infrastructure.excel.ig_header_analyzer import IGHeaderAnalyzer
from app.domain.models.File import ExcelFile
from app.domain.models.ig_excel_structure import WorkbookData


class IGExcelAnalyzer:

    def __init__(self):
        format = IGFormat()
        self.header_analyzer = IGHeaderAnalyzer(format)
        self.metadata_extractor = IGSheetMetadataExtractor(format)

    def analyze(self, file: ExcelFile) -> WorkbookAnalysisResult:
        sheets_analysis = self._analyze_sheets(file)

        if not sheets_analysis:
            raise InvalidFormat(
                "El archivo no contiene ninguna hoja válida con formato del Inventario General"
            )

        university_area_name = get_most_common(
            [result.metadata.university_area for result in sheets_analysis.values()]
        )

        sheet_names = list(sheets_analysis.keys())
        catalog_areas = AreaProducerCatalog(
            [
                AreaProducerCatalogItem(
                    name=result.metadata.producer_area,
                    clave=result.metadata.producer_key,
                    sheet=sheet_name,
                )
                for sheet_name, result in sheets_analysis.items()
            ]
        )

        data = WorkbookData(
            university_area=university_area_name,
            sheet_names=sheet_names,
            catalog_areas=catalog_areas,
        )

        return WorkbookAnalysisResult(sheets_analysis=sheets_analysis, data=data)

    """
        Analiza las hojas del archivo excel (excepto las hojas "cat" y "TA") y valida 
        si contienen la metadata requerida y si sus encabezados son válidos según el formato especificado.
    """

    def _analyze_sheets(self, file: ExcelFile):
        workbook = file.get_workbook()

        sheets_analysis = {}

        for name in workbook.sheetnames:
            if name in {"cat", "TA"}:
                continue

            sheet = workbook[name]
            self.metadata_extractor.set_sheet(sheet)
            metadata = self.metadata_extractor.extract_metadata()
            header_result = self.header_analyzer.validate(sheet)

            sheets_analysis[name] = SheetAnalysisResult(
                metadata=metadata, headers=header_result
            )

        return sheets_analysis
