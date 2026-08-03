from app.domain.ig.models.ig_cell import IGCell


def build_row_cells(row, cols_to_process):
    return {col_index: IGCell() for _, col_index in cols_to_process.items()}


def is_empty_row(row, cols_to_process):

    for _, col_index in cols_to_process.items():

        value = row[col_index]

        if value is None:
            continue

        if str(value).strip():
            return False

    return True


import re


def is_year_separator(row):

    values = []

    for col_index in range(10):
        value = row[col_index]
        if value is None:
            continue

        value = str(value).strip()

        if value:
            values.append(value)

    # Debe existir un único valor no vacío
    if len(values) != 1:
        return False

    # 2024, 2025, 2026, etc.
    return bool(re.fullmatch(r"(19|20)\d{2}", values[0]))
