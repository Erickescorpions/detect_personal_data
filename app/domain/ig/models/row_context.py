from dataclasses import dataclass
from app.domain.ig.models.ig_format import IGHeader


@dataclass
class RowContext:

    row: tuple
    row_idx: int
    cols_to_process: dict
    cells: dict

    def get(self, header: IGHeader):

        col_idx = self.cols_to_process.get(header)

        if col_idx is None:
            return None

        return self.row[col_idx]

    def get_col(self, header: IGHeader):

        return self.cols_to_process.get(header)
