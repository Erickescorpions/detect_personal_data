from app.domain.ig.models.ig_format import IGFormat, IGHeader
from app.domain.ig.analyzers.ig_header_analyzer import IGHeaderAnalyzer
from app.domain.models.excel_file import ExcelFile


def test_valid_headers_in_ig_excel_file():
    """
    GIVEN an IG Excel file with valid headers
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with no errors in headers
    """

    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    sheet = excel_file.get_workbook()["Sheet1"]
    result = IGHeaderAnalyzer(IGFormat()).validate(sheet)

    excel_file.close()

    headers_map = {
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
    }

    assert result.headers_map == headers_map
    assert result.data_row_start == 15
    assert result.observations == []


def test_invalid_headers_in_ig_excel_file():
    """
    GIVEN an IG Excel file with invalid headers
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with errors in headers
    """

    excel_file = ExcelFile("tests/test_files/invalid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    sheet = excel_file.get_workbook()["Sheet1"]
    result = IGHeaderAnalyzer(IGFormat()).validate(sheet)
    print(result)

    excel_file.close()

    assert result.headers_map == {}
    assert result.data_row_start == 0
    assert len(result.observations) > 0
    assert (
        result.observations[0].message
        == 'No se encontró la fila de encabezados requerida en la hoja "Sheet1".'
    )
