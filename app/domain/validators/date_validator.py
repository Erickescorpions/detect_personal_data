def has_valid_date(value) -> bool:
    import pandas as pd
    from datetime import datetime

    if value is None:
        return False

    # Si ya viene como datetime válido (desde Excel)
    if isinstance(value, (pd.Timestamp, datetime)):
        return not pd.isna(value)

    # Si es string vacío
    if isinstance(value, str) and not value.strip():
        return False

    # Forzar formato DD/MM/YYYY
    parsed = pd.to_datetime(
        value,
        format="%d/%m/%Y",
        errors="coerce"
    )

    return not pd.isna(parsed)