import openpyxl


class ExcelFile:

    def __init__(self, file_path):
        self.file_path = file_path
        self._workbook = None

    def load_workbook(self, read_only=False):
        if self._workbook is None:
            self._workbook = openpyxl.load_workbook(
                self.file_path,
                data_only=True,
                read_only=read_only,
                keep_vba=True,
                keep_links=False,
            )

    def get_workbook(self):
        return self._workbook

    def get_sheet_by_name(self, sheet_name):
        return self._workbook[sheet_name]

    def save_workbook(self, output_path):
        if self._workbook:
            self._workbook.save(output_path)

    def close(self):
        if self._workbook is not None:
            self._workbook.close()
            self._workbook = None
