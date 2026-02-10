def build_suggestion_message_no_support(area = ''):
    suggestion_message = 'Unicamente se deberá colocar: \n'
    area_section = '[AREA PRODUCTORA]'
    if area != "":
        area_section = area

    support_section = '[TIPO DE MUEBLE O ESPACIO DONDE SE RESGUARDA LA INFORMACION (ARCHIVERO, SERVIDOR, SERVICIO DE ALMACENAMIENTO EN LA NUBE)]'
    
    return suggestion_message + area_section + ', ' + support_section
    
def build_suggestion_message_specific_location(area = '', supports = []):
    if not supports:
        return build_suggestion_message_no_support(area)
    
    suggestion_message = 'Unicamente se deberá colocar: \n'
    area_section = '[AREA PRODUCTORA]'
    if area != "":
        area_section = area

    canonical_supports = []
    for support in supports:
        canonical_supports.append(support['canonical'])
    
    support_section = ', '.join(canonical_supports)

    return suggestion_message + area_section + ', ' + support_section