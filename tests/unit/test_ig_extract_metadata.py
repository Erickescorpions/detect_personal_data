from datetime import datetime
from app.domain.ig.extractors.ig_sheet_metadata_extractor import (
    IGSheetMetadataExtractor,
)
from app.domain.models.excel_file import ExcelFile
from app.domain.ig.models.ig_format import IGFormat


def test_all_metadata_include():
    """
    GIVEN an IG Excel file with all metadata fields present
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with no errors in metadata
    """
    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    workbook = excel_file.get_workbook()
    sheet = workbook["Sheet1"]
    result = IGSheetMetadataExtractor(IGFormat()).extract_metadata(sheet)
    excel_file.close()

    assert result.fondo == "UNAM"
    assert (
        result.university_area == "DIRECCION GENERAL DE SERVICIOS GENERALES Y MOVILIDAD"
    )
    assert result.university_area_code == "763"
    assert result.producer_area == "DEPARTAMENTO DE PROCESOS ARCHIVISTICOS"
    assert result.producer_key == "2.2"
    assert result.file_type == "TRAMITE"
    assert isinstance(result.delivery_date, datetime)


def test_area_producer_miss():
    """
    GIVEN an IG Excel file with missing producer area metadata field
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with an error in metadata
    """
    excel_file = ExcelFile(
        "tests/test_files/invalid_ig_excel_missing_producer_area.xlsm"
    )
    excel_file.load_workbook(read_only=True)
    workbook = excel_file.get_workbook()
    sheet = workbook["Sheet1"]
    result = IGSheetMetadataExtractor(IGFormat()).extract_metadata(sheet)
    excel_file.close()

    assert (
        result.observations[0].message
        == 'No se encontró el valor para "Área productora".'
    )
