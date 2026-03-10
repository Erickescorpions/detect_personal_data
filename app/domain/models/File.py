import openpyxl

class ExcelFile:

    def __init__(self, file_path):
        self.file_path = file_path
        self._workbook = None

    def load_workbook(self):
        if self._workbook is None:
            try:
                self._workbook = openpyxl.load_workbook(
                    self.file_path,
                    data_only=True,
                    read_only=False,
                    keep_vba=True,
                    keep_links=False
                )
            except Exception as e:
                raise Exception("Error loading workbook: " + str(e))

    def get_workbook(self):
        self.load_workbook()
        return self._workbook

    def get_sheet_by_name(self, sheet_name):
        self.load_workbook()
        return self._workbook[sheet_name]

    def save_workbook(self, output_path):
        if self._workbook:
            self._workbook.save(output_path)

    def close(self):
        if self._workbook:
            self._workbook.close()