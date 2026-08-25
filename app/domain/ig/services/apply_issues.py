def apply_issues(sheet_report, data_row_start, observations):

    for observation in observations:
        observation.row = observation.row + data_row_start

        sheet_report.add(observation)
