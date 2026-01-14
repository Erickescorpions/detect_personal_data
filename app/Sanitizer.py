import pandas as pd
import unicodedata
import re

class Sanitizer:
    @classmethod
    def clean_text(cls, text):
        if pd.isna(text):
            return text
        text = str(text).upper()
        
        # eliminamos todos los saltos de linea y tabulaciones
        text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")
        
        # Normalizar separadores comunes a coma
        text = re.sub(r"[\/\\]", ",", text)

        # normalizamos los acentos
        text = unicodedata.normalize('NFKD', text)
        text = "".join([c for c in text if not unicodedata.combining(c)])

        # Colapsar espacios múltiples
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @classmethod
    def clean_data(cls, df):
        df = df.copy()
        for col in df.columns:
            df[col] = df[col].apply(cls.clean_text)
        return df

if __name__ == "__main__":
    text = "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
    cleaned_text = Sanitizer.clean_text(text)
    print(cleaned_text)

# Resultados obtenidos
# DEPARTAMENTO DE INFORMATICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL
# DEPARTAMENTO DE INFORMATICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL

# "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
# EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NUMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACION, EN COMPUTADORA DELL SIN NUMERO DE SERIE UNAM.