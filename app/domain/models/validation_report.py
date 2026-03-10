from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class ReportItem:
    cell: str
    row: int
    column: str
    message: str

    @staticmethod
    def from_dict(data):
        return ReportItem(**data)


@dataclass
class SheetReport:
    categorias: Dict[str, List[ReportItem]] = field(default_factory=dict)
    formato: List[str] = field(default_factory=list)

    def add(self, category: str, item: ReportItem):
        self.categorias.setdefault(category, []).append(item)

    def add_format_error(self, message: str):
        self.formato.append(message)

    @staticmethod
    def from_dict(data):
        categorias = {
            k: [ReportItem.from_dict(i) for i in v]
            for k, v in data.get("categorias", {}).items()
        }

        return SheetReport(
            categorias=categorias,
            formato=data.get("formato", [])
        )


@dataclass
class ValidationReport:
    sheets: Dict[str, SheetReport] = field(default_factory=dict)

    def add(self, sheet_name: str, category: str, item: ReportItem):
        sheet = self.sheets.setdefault(sheet_name, SheetReport())
        sheet.add(category, item)

    @staticmethod
    def from_dict(data):
        sheets = {
            name: SheetReport.from_dict(sheet)
            for name, sheet in data.get("sheets", {}).items()
        }

        return ValidationReport(sheets=sheets)