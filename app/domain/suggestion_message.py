from .models.ig_parsing import SupportMatch


def _build_violations_section(violations: list | None) -> str:
    if not violations:
        return ""

    lines = ["Se encontraron las siguientes observaciones:"]

    for violation in violations:
        lines.append(f"- {violation.message}")
        if violation.matches:
            matches_str = ", ".join(violation.matches)
            lines.append(f"  Palabras localizadas: {matches_str}")

    return "\n".join(lines)


def build_suggestion_message_no_support(area=None, violations=None):

    suggestion_message = "Únicamente se deberá colocar:\n"

    area_section = area if area else "[AREA PRODUCTORA]"

    support_section = (
        "[TIPO DE MUEBLE O ESPACIO DONDE SE RESGUARDA LA INFORMACIÓN "
        "(EJM. ARCHIVERO, SERVIDOR Ó SERVICIO DE ALMACENAMIENTO EN LA NUBE)]"
    )

    violations_section = _build_violations_section(violations)

    return (
        f"{suggestion_message}"
        f"{area_section}, {support_section}\n\n"
        f"{violations_section}"
    )


def build_suggestion_message_specific_location(
    area=None,
    supports: list[SupportMatch] | None = None,
    violations=None
):

    if not supports:
        return build_suggestion_message_no_support(area, violations)

    suggestion_message = "Únicamente se deberá colocar:\n"

    area_section = area if area else "[AREA PRODUCTORA]"

    canonical_supports = [
        str(support.canonical)
        for support in supports
        if support.canonical
    ]

    support_section = ", ".join(canonical_supports)

    violations_section = _build_violations_section(violations)

    return (
        f"{suggestion_message}"
        f"{area_section}, {support_section}\n\n"
        f"{violations_section}"
    )
