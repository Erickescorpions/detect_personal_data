import pandas as pd
import unicodedata


class Sanitizer:
    @classmethod
    def clean_text(cls, text):
        if pd.isna(text):
            return text
        text = str(text).lower()
        # eliminamos todos los saltos de linea y tabulaciones
        text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")
        # normalizamos los acentos
        text = unicodedata.normalize('NFKD', text)
        text = "".join([c for c in text if not unicodedata.combining(c)])
        return text.strip()

    @classmethod
    def clean_data(cls, df):
        df = df.copy()
        for col in df.columns:
            df[col] = df[col].apply(cls.clean_text)
        return df
