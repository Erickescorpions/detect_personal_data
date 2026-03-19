def find_data_limit(ws):
    target = "el presente inventario"

    for i, row in enumerate(
        ws.iter_rows(min_col=1, max_col=10, values_only=True),
        start=1
    ):
        for value in row:
            if not isinstance(value, str):
                continue

            normalized = value.strip().lower()

            if target in normalized:
                return i - 1

    return -1