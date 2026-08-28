def has_valid_date(value) -> bool:
    from datetime import datetime

    if value is None:
        return False

    # Si ya viene como datetime válido (desde Excel)
    if isinstance(value, (datetime)):
        return True

    # Si es string vacío
    if isinstance(value, str) and not value.strip():
        return False

    # Forzar formato DD/MM/YYYY
    try:
        parsed = datetime.strptime(value, "%d/%m/%Y")
        return True
    except (ValueError, TypeError):
        return False
