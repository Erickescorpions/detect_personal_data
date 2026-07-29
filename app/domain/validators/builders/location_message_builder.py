from app.domain.suggestion_message import (
    build_suggestion_message_no_support,
    build_suggestion_message_specific_location,
)


class LocationMessageBuilder:

    @staticmethod
    def build_location_message(result, parse_result_errors):
        if not result["has_location_issues"]:
            return None

        messages = []

        if parse_result_errors:
            messages.extend(parse_result_errors)

        detections = result["detections"]

        if result["missing_area"]:
            messages.append("No se identificó un área responsable.")

        if result["missing_support"]:
            messages.append("No se identificó ningún soporte documental.")

        if detections:

            messages.append(
                "\n".join(f"{d.message}: {', '.join(d.matches)}" for d in detections)
            )

        return messages
