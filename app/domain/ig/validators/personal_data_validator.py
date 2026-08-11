from app.domain.models.validation_issue import ValidationIssue
from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.models.row_context import RowContext
from app.domain.models.validation_report import Observation


class PersonalDataValidator:

    def __init__(self, review_service):

        self.review_service = review_service

    def validate(self, context: RowContext):

        observations = []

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

            detections = self.review_service.review(value)

            if len(detections) == 0:
                continue

            suggestion_message = "\n".join(
                f"{d.message}: {', '.join(d.matches)}" for d in detections
            )

            for detection in detections:
                observations.append(
                    Observation(
                        message=detection.message,
                        type=detection.type,
                        matches=detection.matches,
                        severity=detection.severity,
                        row=context.row_idx,
                        col=column_idx,
                        register_number=context.get(IGHeader.REGISTRO),
                    )
                )

        return observations
