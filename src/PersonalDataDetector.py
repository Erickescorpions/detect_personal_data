import spacy
import pandas as pd


class PersonalDataDetector:
    def __init__(self):
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except OSError:
            print("El modelo 'es_core_news_sm' no está instalado.")
            exit()

    def detect_names(self, text: str):
        text = str(text)
        doc = self.nlp(text)
        # regresamos todas las entidades que sean de tipo persona
        nombres = [ent.text for ent in doc.ents if ent.label_ == "PER"]
        return nombres

    def detect_personal_data(self, df) -> list:
        personal_data_cols = [2, 8, 9]

        list = []
        # Recorremos fila por fila
        for idx, row in df.iterrows():
            list_per_row = []
            # recorremos las columnas de la fila
            for col in range(len(row)):
                list_per_row.append(False)

            for col in personal_data_cols:
                if col < len(row):
                    val = row.iloc[col]
                    if pd.notna(val):
                        items_found = self.detect_names(val)
                        list_per_row[col] = len(items_found) > 0
            list.append(list_per_row)

        return list
