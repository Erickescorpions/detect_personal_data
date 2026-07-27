from app.domain.services.ig.ig_excel_analyzer import IGExcelAnalyzer

def test_valid_ig_excel_file():
    """
    GIVEN a valid IG Excel file
    WHEN the file is analyzed
    THEN expected to return a WorkbookAnalysisResult object with the correct data
    """
    analyzer = IGExcelAnalyzer()
    result = analyzer.analyze("tests/unit/test_files/valid_ig_excel.xlsx")

    expected = [
        {
            "area": "DEPARTAMENTO DE INFORMATICA",
            "supports": [
                {
                    "canonical": "SERVIDOR",
                    "category": "DIGITAL",
                    "raw": "SERVIDOR CENTRAL"
                },
                {
                    "canonical": "ARCHIVERO",
                    "category": "FISICO",
                    "raw": "ARCHIVERO PRINCIPAL"
                }
            ]
        },
        {
            "area": "SECRETARIA GENERAL",
            "supports": [
                {
                    "canonical": "REPISA",
                    "category": "FISICO",
                    "raw": "REPISA CON NÚMERO DE RESGUARDO 02425095"
                }
            ]
        }
    ]

    assert result == expected