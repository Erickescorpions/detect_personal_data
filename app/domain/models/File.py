import openpyxl

class ExcelFile:
    _workbook = None
    def __init__(self, file_path):
        self.file_path = file_path
        try:
            self._workbook = openpyxl.load_workbook(self.file_path, keep_vba=True, keep_links=True)
        except Exception as e:
            raise Exception("Error loading workbook: " + str(e))

    def load_workbook(self):
        try:
            self._workbook = openpyxl.load_workbook(self.file_path, keep_vba=True, keep_links=True)
        except Exception as e:
            raise Exception("Error loading workbook: " + str(e))

    def get_workbook(self):
        if self._workbook is None:
            self.load_workbook()
        return self._workbook

    def get_sheet_by_name(self, sheet_name):
        if self._workbook is None:
            self.load_workbook()
        return self._workbook[sheet_name]

    def save_workbook(self, output_path):
        if self._workbook is not None:
            self._workbook.save(output_path)
