from app.domain.models.validation_issue import ValidationIssue
from app.domain.ig_format import IGHeader
from app.domain.models.row_context import RowContext

# -------------------------------------------------------------------------------
# ---  REVISION DE DATOS PERSONALES EN NOMBRE DEL EXPEDIENTE, DOCUMENTACION,  ---
# ---                          UBICACION Y OBSERVACIONES                      ---
# -------------------------------------------------------------------------------
# Los datos personales que se revisan son:
# 1. Nombres de personas
# 2. Correos electrónicos
# 3. CURP
# 4. RFC
# 5. Números telefónicos
# 6. Números de cuenta bancaria o CLABE
# 7. NSS
# 8. Nombres de sistemas institucionales
# 9. Rutas o enlaces a plataformas en la nube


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

            if value is None:
                continue

            result = self.review_service.review(value)

            if not result["has_personal_data"]:
                continue

            suggestion_message = "\n".join(
                result["comments"]
            )

            issues.append(
                ValidationIssue(
                    category="datos_personales",
                    message=suggestion_message,
                    row=context.row_idx,
                    column=column_idx
                )
            )

        return issues
