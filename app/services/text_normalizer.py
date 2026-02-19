import pandas as pd
import unicodedata
import regex as re

def normalize_text(text: str) -> str:
    if pd.isna(text):
        return text

    text = str(text).upper()
    text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")

    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))

    text = re.sub(r"\s+", " ", text)

    return text.strip()
