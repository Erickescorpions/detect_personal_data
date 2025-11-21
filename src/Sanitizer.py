import pandas as pd
import unicodedata


class Sanitizer:
    @classmethod
    def clean_text(cls, text):
        if pd.isna(text):
            return text
        text = str(text).lower()
        text = unicodedata.normalize('NFKD', text)
        text = "".join([c for c in text if not unicodedata.combining(c)])
        clean = "".join([c for c in text if c.isalnum() or c.isspace()])
        return clean.strip()

    @classmethod
    def clean_data(cls, df):
        df = df.copy()
        for col in df.columns:
            df[col] = df[col].apply(cls.clean_text)
        return df
