from app.domain.models.excel_file import ExcelFile


def load_workbooks(file_path: str):
    """
    carga la instancia de lectura y escritura de un archivo excel
    """
    # cargamos el excel en modo lectura
    excel_instance = ExcelFile(file_path)
    excel_instance.load_workbook(read_only=True)

    # instancia para escribir
    excel_instance_w = ExcelFile(file_path)
    excel_instance_w.load_workbook()

    return excel_instance, excel_instance_w


def load_workbook_read(file_path: str):
    # cargamos el excel en modo lectura
    excel_instance = ExcelFile(file_path)
    excel_instance.load_workbook(read_only=True)
    return excel_instance


def load_workbook_write(file_path: str):
    # cargamos el excel en modo escritura
    excel_instance_w = ExcelFile(file_path)
    excel_instance_w.load_workbook()
    return excel_instance_w
