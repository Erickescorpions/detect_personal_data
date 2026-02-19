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
