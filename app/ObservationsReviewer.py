import unicodedata


def normalize(text) -> str:
    if text is None:
        return ""

    text = str(text).strip().upper()
    text = unicodedata.normalize('NFKD', text)
    return "".join(
        c for c in text
        if not unicodedata.combining(c)
    )

# recibimos la fila


def indicate_type_support(value):
    # 1 la celd de observaciones debe tener el tipo de soporte
    supports = ["DIGITAL", "ELECTRONICO", "FISICO"]

    # primero revisamos que diga el tipo de soporte
    for support in supports:
        if support in value:
            return True

    return False


def review_observations(row, headers):
    date_end_col = headers.map["CIERRE"] - 1
    observations_col = headers.map["OBSERVACIONES"] - 1

    observation_value = normalize(row.iloc[observations_col])
    indicate_type_support = indicate_type_support(observation_value)

    date_end_value = normalize(row.iloc[date_end_col])
    if date_end_value:
        # debe indicar el numero de fojas o el tamano en mg
        
