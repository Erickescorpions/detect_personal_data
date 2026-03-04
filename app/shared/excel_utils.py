from openpyxl.utils import get_column_letter


def build_cell_reference(row_idx: int, col_idx: int, data_row_start: int):
    row = row_idx + data_row_start
    column = get_column_letter(col_idx + 1)

    return {
        "cell": f"{column}{row}",
        "row": row,
        "column": column
    }