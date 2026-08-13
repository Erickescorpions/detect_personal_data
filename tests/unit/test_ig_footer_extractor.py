from app.application.use_cases.process_sheet import find_data_limit
from app.domain.ig.extractors.ig_footer_extractor import IGFooterExtractor
from app.domain.models.excel_file import ExcelFile


def test_get_footer_cells():
    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    sheet = excel_file.get_workbook()["Sheet1"]

    _, footer_row = find_data_limit(sheet, 1)

    cells = IGFooterExtractor()._get_footer_cells(sheet, footer_row)

    assert len(cells) == IGFooterExtractor.FOOTER_EXPECTED_VALUES


def test_validate_structure():
    footer_cells = [
        "el presente inventario consta de",
        2,
        "paginas y ampara la cantidad de",
        5,
        "expedientes de los anos de",
        "2020, 2021",
        "contenidos en",
        3,
        "cajas, con un peso aproximado de",
        12.5,
        "kg",
        "y un tamano de",
        5.0,  # tamaño
        "MB.",
    ]

    valid = IGFooterExtractor()._validate_structure(footer_cells)

    assert valid is True


def test_get_footer_data():
    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    sheet = excel_file.get_workbook()["Sheet1"]

    _, footer_row = find_data_limit(sheet, 1)

    footer = IGFooterExtractor().extract(sheet, footer_row)

    # valores obtenidos del excel directamente
    assert footer.pages == 1
    assert footer.expedientes == 3
    assert footer.years == "2024, 2025, 2026"
    assert footer.boxes == "X"
    assert footer.weight == 1
    assert footer.size == 4171.31
