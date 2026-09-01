from app.domain.ig.models.ig_cell import IGCell
import re


def build_row_cells(row, cols_to_process):
    return {col_index: IGCell() for _, col_index in cols_to_process.items()}


def is_empty_row(row, cols_to_process) -> bool:
    return all(
        value is None or not str(value).strip()
        for col_index in cols_to_process.values()
        for value in [row[col_index]]
    )


def is_year_separator(row) -> bool:
    values = [
        str(value).strip()
        for value in row[:10]
        if value is not None and str(value).strip()
    ]

    return len(values) == 1 and bool(re.fullmatch(r"(19|20)\d{2}", values[0]))
