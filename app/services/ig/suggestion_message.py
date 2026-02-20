from app.models.ig_parsing import SupportMatch

def build_suggestion_message_no_support(area=None):
    suggestion_message = 'Unicamente se deberá colocar: \n'

    area_section = area if area else '[AREA PRODUCTORA]'

    support_section = (
        '[TIPO DE MUEBLE O ESPACIO DONDE SE RESGUARDA LA INFORMACION '
        '(ARCHIVERO, SERVIDOR, SERVICIO DE ALMACENAMIENTO EN LA NUBE)]'
    )

    return f"{suggestion_message}{area_section}, {support_section}"

def build_suggestion_message_specific_location(area=None, supports: list[SupportMatch] =None):
    if not supports:
        return build_suggestion_message_no_support(area)

    suggestion_message = 'Unicamente se deberá colocar: \n'

    area_section = area if area else '[AREA PRODUCTORA]'

    canonical_supports = []
    for support in supports:
        canonical_value = support.canonical
        if canonical_value:
            canonical_supports.append(str(canonical_value))

    support_section = ', '.join(canonical_supports)

    return f"{suggestion_message}{area_section}, {support_section}"
