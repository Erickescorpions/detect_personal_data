def find_data_limit(ws):
    for row in ws.iter_rows():
        for cell in row:
            if cell.value and isinstance(cell.value, str):
                if "El presente inventario" in cell.value:
                    return cell.row - 1
    return -1
