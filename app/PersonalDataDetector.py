import spacy
import pandas as pd
import re


class PersonalDataDetector:

    def __init__(self):
        try:
            self.nlp = spacy.load("es_core_news_sm")
            self.abs_path_regex = re.compile(r'''
            \b(
                ([A-Za-z]:\s*[\\/](?:[^<>:"/\\|?*\r\n]+(?:[ \t]+[^<>:"/\\|?*\r\n]+)*[\\/]?)*)
            )\b
            ''', re.VERBOSE | re.UNICODE)
        except OSError:
            print("El modelo 'es_core_news_sm' no está instalado.")
            exit()

    def detect_names(self, text: str):
        text = str(text)
        doc = self.nlp(text)
        # regresamos todas las entidades que sean de tipo persona
        nombres = [ent.text for ent in doc.ents if ent.label_ == "PER"]
        return nombres

    def detect_filesystem_path(self, text: str):
        matches = [m.group(0) for m in self.abs_path_regex.finditer(str(text))]

        paths = []
        for match in matches:
            if match.startswith(("http://", "https://", "www.")):
                continue
            paths.append(match)
        return paths

    def detect_emails(self, text: str):
        patron = r'(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}'
        return re.findall(patron, str(text))

    def detect_personal_data(self, df) -> dict:
        personal_data_cols = [2, 8, 9]

        personal_data_detected = {}

        for idx, row in df.iterrows():

            # Inicializamos el diccionario para esta fila
            personal_data_detected[idx] = {}

            # Recorremos solo las columnas que te interesan
            for col in personal_data_cols:
                if col < len(row):
                    personal_data_detected[idx][col] = {}
                    val = row.iloc[col]

                    if pd.notna(val):
                        names_found = self.detect_names(val)
                        paths_found = self.detect_filesystem_path(val)
                        emails_found = self.detect_emails(val)

                        # Si encontró algo, lo guardamos
                        if names_found:
                            personal_data_detected[idx][col]['personal_names'] = names_found

                        if paths_found:
                            personal_data_detected[idx][col]['filesystem_paths'] = paths_found

                        if emails_found:
                            personal_data_detected[idx][col]['emails'] = emails_found

        return personal_data_detected
