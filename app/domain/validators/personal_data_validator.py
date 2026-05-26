from app.domain.models.validation_issue import ValidationIssue
from app.domain.ig_format import IGHeader
from app.domain.models.row_context import RowContext
from app.domain.models.detection_payload import DetectionPayload


class PersonalDataValidator:

    def __init__(self, review_service):

        self.review_service = review_service

    def validate(
        self,
        context: RowContext
    ):

        issues = []

        headers_to_review = [
            IGHeader.EXPEDIENTE,
            IGHeader.DOCUMENTACION,
            IGHeader.UBICACION,
            IGHeader.OBSERVACIONES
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

            formatted_detections = []

            for detection in detections:
                formatted_detections.append(
                    DetectionPayload(
                        type=detection["type"],
                        severity=detection["severity"],
                        message=detection["message"],
                        matches=detection["matches"]
                    )
                )

            suggestion_message = "\n".join(
                f"{d.message}: {', '.join(d.matches)}"
                for d in formatted_detections
            )

            issues.append(
                ValidationIssue(
                    category="datos_personales",
                    message=suggestion_message,
                    detections=formatted_detections,
                    row=context.row_idx,
                    column=column_idx
                )
            )

        return issues
