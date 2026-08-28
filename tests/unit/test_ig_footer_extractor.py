from app.application.use_cases.process_sheet import find_data_limit
from app.domain.ig.extractors.ig_footer_extractor import IGFooterExtractor
from app.domain.models.excel_file import ExcelFile


def test_get_footer_cells_get_values():
    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    sheet = excel_file.get_workbook()["Sheet1"]

    _, footer_row = find_data_limit(sheet, 1)

    cells = IGFooterExtractor()._get_footer_cells(sheet, footer_row)

    assert len(cells) > 0


def test_validate_structure_with_valid_markers():
    footer_cells = [
        "el presente inventario consta de",
        None,
        None,
        "paginas y ampara la cantidad de",
        None,
        "expedientes de los anos de",
        "2020, 2021",
        "contenidos en",
        None,
        "cajas, con un peso aproximado de",
        12.5,
        "kg",
        "y un tamano de",
        5.0,
        "MB.",
    ]

    valid = IGFooterExtractor()._validate_structure(footer_cells)

    assert valid is True


def test_validate_structure_returns_false_when_marker_is_missing():
    footer_cells = [
        "el presente inventario consta de",
        10,
        "paginas y ampara la cantidad de",
        25,
        "expedientes de los anos de",
        "2020, 2021",
        "contenidos en",
        "X",
        "cajas, con un peso aproximado de",
        12.5,
        # falta "kg"
        "y un tamano de",
        5.0,
        "MB.",
    ]

    valid = IGFooterExtractor()._validate_structure(footer_cells)

    assert valid is False


def test_validate_structure_returns_false_when_markers_are_out_of_order():
    footer_cells = [
        "el presente inventario consta de",
        10,
        "expedientes de los anos de",
        "2020, 2021",
        "paginas y ampara la cantidad de",
        25,
        "contenidos en",
        "X",
        "cajas, con un peso aproximado de",
        12.5,
        "kg",
        "y un tamano de",
        5.0,
        "MB.",
    ]

    valid = IGFooterExtractor()._validate_structure(footer_cells)

    assert valid is False


def test_validate_structure_returns_false_when_footer_is_empty():
    valid = IGFooterExtractor()._validate_structure([])

    assert valid is False


def test_extract_value_between_markers():
    footer_cells = [
        "el presente inventario consta de",
        None,
        None,
        11,
        "paginas y ampara la cantidad de",
    ]

    value = IGFooterExtractor()._extract_value_between(
        footer_cells,
        "el presente inventario consta de",
        "paginas y ampara la cantidad de",
    )

    assert value == 11


def test_extract_value_between_markers_returns_none_when_value_is_missing():
    footer_cells = [
        "el presente inventario consta de",
        None,
        None,
        "paginas y ampara la cantidad de",
    ]

    value = IGFooterExtractor()._extract_value_between(
        footer_cells,
        "el presente inventario consta de",
        "paginas y ampara la cantidad de",
    )

    assert value is None


def test_extract_value_between_markers_returns_none_when_value_is_missing():
    footer_cells = [
        "el presente inventario consta de",
        None,
        None,
        "paginas y ampara la cantidad de",
    ]

    value = IGFooterExtractor()._extract_value_between(
        footer_cells,
        "el presente inventario consta de",
        "paginas y ampara la cantidad de",
    )

    assert value is None


def test_extract_valid_values_with_no_kg():
    footer_cells = [
        "el presente inventario consta de",
        1,
        "paginas y ampara la cantidad de",
        3,
        "expedientes de los anos de",
        "2024, 2025, 2026",
        "contenidos en",
        "X",
        "cajas, con un peso aproximado de",
        "X",
        "kg",
        "y un tamano de",
        4171.31,
        "MB.",
    ]

    values = IGFooterExtractor()._extract_values(footer_cells)

    assert values["pages"] == 1
    assert values["expedientes"] == 3
    assert values["years"] == "2024, 2025, 2026"
    assert values["boxes"] == "X"
    assert values["weight"] == "X"
    assert values["size"] == 4171.31


def test_validate_extracted_values():
    values = {
        "pages": 1,
        "expedientes": 3,
        "years": "2024, 2025, 2026",
        "boxes": "X",
        "weight": "X",
        "size": 4171.31,
    }

    observations = IGFooterExtractor()._validate_values(values)

    assert len(observations) == 0


def test_validate_extracted_values_with_invalid_values():
    values = {
        "pages": 0,
        "expedientes": -1,
        "years": "",
        "boxes": "",
        "weight": -5,
        "size": -100,
    }

    observations = IGFooterExtractor()._validate_values(values)

    assert len(observations) == 6


def test_get_footer_data():
    excel_file = ExcelFile("tests/test_files/valid_ig_excel.xlsm")
    excel_file.load_workbook(read_only=True)
    sheet = excel_file.get_workbook()["Sheet1"]

    _, footer_row = find_data_limit(sheet, 1)

    footer = IGFooterExtractor().extract(sheet, footer_row)

    assert footer.pages == 1
    assert footer.expedientes == 3
    assert footer.years == "2024, 2025, 2026"
    assert footer.boxes == "X"
    assert footer.weight == 1
    assert footer.size == 4171.31
