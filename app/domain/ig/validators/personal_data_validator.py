from app.domain.models.validation_issue import ValidationIssue
from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.models.row_context import RowContext


class PersonalDataValidator:

    def __init__(self, review_service):

        self.review_service = review_service

    def validate(self, context: RowContext):

        issues = []

        headers_to_review = [
            IGHeader.EXPEDIENTE,
            IGHeader.DOCUMENTACION,
            IGHeader.UBICACION,
            IGHeader.OBSERVACIONES,
        ]

        for header in headers_to_review:

            column_idx = context.get_col(header)

            value = context.get(header)

            if not value:
                continue

            result = self.review_service.review(value)

            if not result["has_personal_data"]:
                continue

            detections = result["detections"]

            suggestion_message = "\n".join(
                f"{d.message}: {', '.join(d.matches)}" for d in detections
            )

            issues.append(
                ValidationIssue(
                    category="datos_personales",
                    message=suggestion_message,
                    detections=detections,
                    row=context.row_idx,
                    column=column_idx,
                )
            )

        return issues
