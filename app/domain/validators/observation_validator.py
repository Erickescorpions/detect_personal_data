from app.domain.models.validation_issue import ValidationIssue
from app.domain.services.observations_review import observations_review


class ObservationValidator:

    def validate(
        self,
        observations_value,
        date_end_value,
        supports,
        row_idx,
        column_idx
    ):

        issues = []

        review = observations_review(
            observations_value,
            date_end_value,
            supports
        )

        if not review.errors:
            return issues

        for error in review.errors:

            issues.append(
                ValidationIssue(
                    category="soporte_del_expediente",
                    message=error,
                    row=row_idx,
                    column=column_idx
                )
            )

        return issues