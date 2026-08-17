def apply_issues(observations, cells, sheet_report, data_row_start):

    for observation in observations:
        cell = cells[observation.col]
        cell.is_valid = False
        observation.row = observation.row + data_row_start

        sheet_report.add(observation)
