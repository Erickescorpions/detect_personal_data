from app.domain.models.validation_issue import ValidationIssue
from app.domain.models.ig_parsing import ParseResult

class LocationValidator:

    def __init__(self, parser, location_review):
        self.parser = parser
        self.location_review = location_review

    def validate(
        self,
        value,
        area_names,
        row_idx,
        column_idx
    ):

        issues = []

        parse_result: ParseResult = self.parser.parse(
            value,
            area_names
        )

        messages = []

        if parse_result.errors:
            messages.extend(parse_result.errors)

        result = self.location_review.review(parse_result)

        if result.has_violation:
            messages.append(result.suggestion_message)

        for message in messages:
            issues.append(
                ValidationIssue(
                    category="ubicacion_especifica",
                    message=message,
                    row=row_idx,
                    column=column_idx
                )
            )

        return issues, parse_result