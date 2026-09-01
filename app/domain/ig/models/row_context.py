from dataclasses import dataclass
from datetime import datetime
from app.domain.ig.models.ig_format import IGHeader
from app.shared.string_utils import normalize


@dataclass
class RowContext:

    row: tuple
    row_idx: int
    register_number: int
    cols_to_process: dict

    def get(self, header: IGHeader):

        col_idx = self.cols_to_process.get(header)

        if col_idx is None:
            return None

        value = self.row[col_idx]
        return value

    def get_text(self, header: IGHeader):
        col_idx = self.cols_to_process.get(header)

        if col_idx is None:
            return ""

        value = self.row[col_idx]

        if value is None:
            return ""

        return normalize(value)

    def get_datetime(self, header: IGHeader):
        value = self.get(header)

        if value is None:
            return None

        if isinstance(value, datetime):
            return value

        if isinstance(value, str):
            try:
                return datetime.strptime(value.strip(), "%d/%m/%Y")
            except ValueError:
                return None

        return None

    def get_col(self, header: IGHeader):

        return self.cols_to_process.get(header)
