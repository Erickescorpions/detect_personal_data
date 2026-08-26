import re
import unicodedata
import pandas as pd


def normalize(text: str | None) -> str:
    if text is None or pd.isna(text):
        return ""

    text = str(text).strip().upper()

    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\s+", " ", text)

    return text


def normalize_lower(text: str | None) -> str:
    if text is None or pd.isna(text):
        return ""

    text = str(text).strip().lower()

    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\s+", " ", text)

    return text


def normalize_row(text: str | None) -> str:
    if text is None or pd.isna(text):
        return ""

    text = str(text).strip().upper()

    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\s+", " ", text)

    return text


def get_most_common(items: list[str]):
    items = [item for item in items if item != ""]

    if not items:
        return None

    return max(set(items), key=items.count)
