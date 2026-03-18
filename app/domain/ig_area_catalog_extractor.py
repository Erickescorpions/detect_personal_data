import openpyxl as px
from app.shared.string_utils import normalize


class IGAreaCatalogExtractor:
    @staticmethod
    def extract_university_area_name(workbook: px.Workbook) -> str:
        try:
            for sheet_name in workbook.sheetnames:
                if sheet_name in {"cat", "TA"}:
                    continue

                ws = workbook[sheet_name]

                for i in range(1, 12):
                    raw_value = ws[f"A{i}"].value
                    if not raw_value:
                        continue

                    value = normalize(raw_value)

                    if value.startswith("AREA UNIVERSITARIA:"):
                        # buscamos el valor de la columna desde la fila C
                        for j in range(0, 10):
                            letter = chr(ord('B') + j)
                            col_value = ws[f"{letter}{i}"].value
                            if col_value:
                                return normalize(col_value.strip())

            return ""
        except Exception as e:
            print("An error occurred:", e)
            return ""

    @staticmethod
    def get_area_catalog(workbook: px.Workbook, sheet_names) -> list[dict]:
        area_catalog = []

        for sheet_name in sheet_names:
            ws = workbook[sheet_name]

            area = None
            clave = None

            for row in ws.iter_rows(min_row=1, max_row=12, min_col=1, max_col=5, values_only=True):

                for i, cell_value in enumerate(row):

                    if cell_value is None or cell_value == "":
                        continue

                    cell_value_normalized = normalize(cell_value)

                    # AREA PRODUCTORA
                    if cell_value_normalized.startswith("AREA PRODUCTORA"):
                        for j in range(i + 1, len(row)):
                            if row[j] is not None and row[j] != "":
                                area = normalize(row[j])
                                break

                    # TODO: revisar porque no siempre encuentra la clave
                    # CLAVE
                    if "CLAVE" in cell_value_normalized:
                        for j in range(i + 1, len(row)):
                            if row[j] is not None and row[j] != "":
                                clave = normalize(row[j])
                                break

            area_catalog.append({
                "name": area,
                "clave": clave,
                "sheet": sheet_name
            })

        return area_catalog
