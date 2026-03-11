def find_data_limit(ws):
    for i, row in enumerate(
        ws.iter_rows(min_col=1, max_col=10, values_only=True), start=1
    ):
        for value in row:
            if isinstance(value, str) and "El presente inventario" in value:
                return i - 1
    return -1