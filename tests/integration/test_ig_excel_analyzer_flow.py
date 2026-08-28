from datetime import datetime
from app.domain.models.excel_file import ExcelFile
from app.domain.models.area_producer_catalog import (
    AreaProducerCatalog,
    AreaProducerCatalogItem,
)

from app.domain.ig.models.sheet_metadata import SheetMetadata
from app.domain.ig.models.ig_excel_structure import WorkbookData
from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.models.sheet_analysis_result import SheetAnalysisResult
from app.domain.ig.models.workbook_analysis_result import WorkbookAnalysisResult
from app.domain.ig.analyzers.ig_excel_analyzer import IGExcelAnalyzer
from app.domain.ig.models.ig_header_validation_result import HeaderAnalyzerResult


def test_valid_ig_excel_file():
    """
    GIVEN a valid IG Excel file
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with the correct data
    """
    analyzer = IGExcelAnalyzer()
    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    result = analyzer.analyze(excel_file)

    excel_file.close()

    expected = WorkbookAnalysisResult(
        sheets_analysis={
            "Sheet1": SheetAnalysisResult(
                metadata=SheetMetadata(
                    errors=[],
                    fondo="UNAM",
                    university_area="DIRECCION GENERAL DE SERVICIOS GENERALES Y MOVILIDAD",
                    university_area_code="763",
                    file_type="TRAMITE",
                    producer_area="DEPARTAMENTO DE PROCESOS ARCHIVISTICOS",
                    producer_key="2.2",
                    delivery_date=datetime(2026, 7, 1, 0, 0, 0),
                ),
                headers=HeaderAnalyzerResult(
                    headers_map={
                        IGHeader.REGISTRO: 1,
                        IGHeader.CLASIFICACION: 2,
                        IGHeader.EXPEDIENTE: 3,
                        IGHeader.DOCUMENTACION: 4,
                        IGHeader.APERTURA: 5,
                        IGHeader.CIERRE: 6,
                        IGHeader.AT: 7,
                        IGHeader.AC: 8,
                        IGHeader.UBICACION: 9,
                        IGHeader.OBSERVACIONES: 10,
                    },
                    data_row_start=15,
                    errors=[],
                ),
            )
        },
        data=WorkbookData(
            sheet_names=["Sheet1"],
            university_area="DIRECCION GENERAL DE SERVICIOS GENERALES Y MOVILIDAD",
            catalog_areas=AreaProducerCatalog(
                areas=[
                    AreaProducerCatalogItem(
                        name="DEPARTAMENTO DE PROCESOS ARCHIVISTICOS",
                        clave="2.2",
                        sheet="Sheet1",
                    )
                ]
            ),
        ),
    )

    assert result.data.sheet_names == ["Sheet1"]

    sheet = result.sheets_analysis["Sheet1"]

    assert sheet.metadata.producer_area == "DEPARTAMENTO DE PROCESOS ARCHIVISTICOS"
    assert sheet.metadata.producer_key == "2.2"

    assert sheet.headers.data_row_start == 15
    assert sheet.headers.errors == []

    assert result == expected


def test_invalid_ig_excel_file():
    """
    GIVEN an invalid IG Excel file
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with errors
    """
    analyzer = IGExcelAnalyzer()
    excel_file = ExcelFile("tests/test_files/invalid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    result = analyzer.analyze(excel_file)

    excel_file.close()

    assert result.data.sheet_names == ["Sheet1"]

    sheet = result.sheets_analysis["Sheet1"]

    assert sheet.metadata.errors != []
    assert sheet.headers.errors != []
