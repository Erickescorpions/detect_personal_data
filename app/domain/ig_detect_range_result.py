def find_data_limit(
    ws,
    registro_col
):

    target = "el presente inventario"

    last_record_row = -1

    for i, row in enumerate(
        ws.iter_rows(values_only=True),
        start=1
    ):
        footer_values = row[:5]

        for value in footer_values:

            if not isinstance(value, str):
                continue

            normalized = value.strip().lower()

            if target in normalized:
                return last_record_row

        registro_value = row[registro_col]

        if registro_value is None:
            continue

        if str(registro_value).strip():
            last_record_row = i

    return -1