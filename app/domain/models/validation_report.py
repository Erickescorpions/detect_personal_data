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
    order: int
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
            order=data.get("order", 0),
            categorias=categorias,
            formato=data.get("formato", [])
        )


@dataclass
class ValidationReport:
    sheets: Dict[str, SheetReport] = field(default_factory=dict)
    _order_counter: int = field(default=0, init=False, repr=False)

    def add(self, sheet_name: str, category: str, item: ReportItem):
        if sheet_name not in self.sheets:
            self.sheets[sheet_name] = SheetReport(order=self.next_order())

        sheet = self.sheets[sheet_name]
        sheet.add(category, item)

    def next_order(self):
        self._order_counter += 1
        return self._order_counter
    
    def get_sheets_in_order(self):
        return sorted(self.sheets.items(), key=lambda x: x[1].order)

    @staticmethod
    def from_dict(data):
        sheets = {
            name: SheetReport.from_dict(sheet)
            for name, sheet in data.get("sheets", {}).items()
        }

        return ValidationReport(sheets=sheets)