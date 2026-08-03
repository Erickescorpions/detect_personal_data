from dataclasses import asdict
from app.domain.ig.utils.suggestion_message import (
    build_suggestion_message_no_support,
    build_suggestion_message_specific_location,
)


class LocationMessageBuilder:

    @staticmethod
    def build_location_message(result, parse_result_errors):
        messages = []

        if len(parse_result_errors) > 0:
            messages.extend(parse_result_errors)

        detections = result["detections"]

        if result["missing_area"]:
            messages.append("No se identificó un área responsable.")

        if result["missing_support"]:
            messages.append(
                # "No se identificó el tipo de resguardo de la documentación. Indique únicamente el tipo (p. ej., ARCHIVERO, REPISA, MUEBLE, SERVIDOR, CORREO ELECTRÓNICO o ALMACENAMIENTO EN LA NUBE), sin incluir información específica."
                "Indique únicamente el tipo de resguardo de la documentación, sin proporcionar información específica."
            )

        if detections:

            messages.append(
                "\n".join(f"{d.message}: {', '.join(d.matches)}" for d in detections)
            )

        return messages
