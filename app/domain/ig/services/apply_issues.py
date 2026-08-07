from app.domain.models.validation_report import ReportItem, ReportSummary
from app.shared.excel_utils import build_cell_reference


def apply_issues(issues, cells, sheet_report, data_row_start, append_message):

    for issue in issues:

        cell = cells[issue.column]

        cell.is_valid = False

        cell_ref = build_cell_reference(issue.row, issue.column, data_row_start)

        sheet_report.add(
            issue.category,
            ReportItem(
                cell=cell_ref["cell"],
                row=cell_ref["row"],
                column=cell_ref["column"],
                detections=issue.detections,
            ),
        )
