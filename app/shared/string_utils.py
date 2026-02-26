import re
import unicodedata

def normalize(text: str | None) -> str:
    if text is None:
        return ""

    text = str(text).strip().upper()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\s+", " ", text)

    return text