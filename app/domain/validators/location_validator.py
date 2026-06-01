from app.domain.models.validation_issue import ValidationIssue
from app.domain.models.ig_parsing import ParseResult
from app.domain.models.row_context import RowContext
from app.domain.ig_format import IGHeader
from app.domain.models.detection_payload import DetectionPayload

from app.domain.suggestion_message import (
    build_suggestion_message_no_support,
    build_suggestion_message_specific_location,
)

# --------------------------------------------------------------------------------------
# ---  PARSEO DE UBICACION PARA OBTENER LOS SOPORTES Y LA OFICINA DONDE SE RESGUARDA ---
# --------------------------------------------------------------------------------------
# el parseo consiste en
# 1. Detectar el area donde se resguarda el expediente (si no se detecta, es una violacion)
# 2. Detectar los soportes reportados en la ubicacion (si no se detecta ninguno, es una violacion)
# 3. Detectar violaciones de formato (orden, uso de comas, etc)
# 4. Detectar fragmentos de texto que puedan indicar violaciones de contenido, se les considerara fragmentos
# si no se encuentra un soporte (como numeros de serie de muebles, nombres de sistemas institucionales, correos electronicos, indicadores espaciales, descripcion de muebles)

# --------------------------------------------------------------------
# ---  REVISION DE UBICACION PARA DETECTAR VIOLACIONES DE FORMATO  ---
# ---                 Y DE CONTENIDO (OFICINA Y SOPORTES)          ---
# --------------------------------------------------------------------

# se revisa:
# 1. Si no se detectó un área, es una violación
# 2. Si no se detectaron soportes, es una violación
# 3. Si se detectaron violaciones en el texto (como numeros de series de mueble, nombres de sistemas
# institucionales, correos electronicos, indicadores espaciales, descripcion de muebles) es una violación
# 4. Si existen fragmentos, es una violacion


class LocationValidator:

    def __init__(self, parser, location_review):
        self.parser = parser
        self.location_review = location_review

    def validate(self, context: RowContext, area_names):

        issues = []
        row_idx = context.row_idx
        column_idx = context.get_col(IGHeader.UBICACION)
        ubication_value = context.get(IGHeader.UBICACION)

        parse_result: ParseResult = self.parser.parse(
            context.get(IGHeader.UBICACION), area_names
        )

        # si esta vacia, se reporta como una violacion de formato (no se detecto un area ni soportes)
        if not ubication_value or ubication_value.strip() == "":
            issues.append(
                ValidationIssue(
                    category="ubicacion_especifica",
                    message="No se identificó un área responsable ni soportes documentales.",
                    row=row_idx,
                    column=column_idx,
                )
            )
            return issues, parse_result

        messages = []

        if parse_result.errors:
            messages.extend(parse_result.errors)

        result = self.location_review.review(parse_result)

        if not result["has_location_issues"]:
            return issues, parse_result

        formatted_detections = []

        for detection in result["detections"]:

            formatted_detections.append(
                DetectionPayload(
                    type=detection["type"],
                    severity=detection["severity"],
                    message=detection["message"],
                    matches=detection["matches"],
                )
            )

        if result["missing_area"]:
            messages.append("No se identificó un área responsable.")

        if result["missing_support"]:
            messages.append("No se identificó ningún soporte documental.")

        # mensaje demasiado especifico, por el momento no se usara
        # if result["missing_support"]:
        #     messages.append(build_suggestion_message_no_support(
        #         parse_result.area,
        #     ))
        # else:
        #     messages.append(build_suggestion_message_specific_location(
        #         parse_result.area,
        #         parse_result.supports,
        #     ))

        # messages.extend(result["analysis_fragments"])

        if formatted_detections:

            messages.append(
                "\n".join(
                    f"{d.message}: {', '.join(d.matches)}" for d in formatted_detections
                )
            )

        if messages:

            issues.append(
                ValidationIssue(
                    category="ubicacion_especifica",
                    message="\n".join(messages),
                    detections=formatted_detections,
                    row=row_idx,
                    column=column_idx,
                )
            )

        return issues, parse_result
