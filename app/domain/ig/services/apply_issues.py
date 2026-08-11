from app.shared.excel_utils import build_cell_reference


def apply_issues(observations, cells, sheet_report, data_row_start):

    for observation in observations:
        cell = cells[observation.col]
        cell.is_valid = False
        cell_ref = build_cell_reference(
            observation.row, observation.col, data_row_start
        )

        sheet_report.add(observation)
