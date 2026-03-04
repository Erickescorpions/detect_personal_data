import spacy
import pandas as pd
import re
import re
import spacy


class PersonalDataDetector:

    def __init__(self):
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except OSError:
            raise RuntimeError("Modelo es_core_news_sm no instalado")

    def detect_names(self, text: str):
        # Patrón que requiere título profesional al inicio
        pattern = r'''
            \b
            (?:DR|DRA|MTRO|MTRA|ING|LIC|PROF|SR|SRA|SRTA|ARQ|PSIC)\.?
            \s+
            [A-ZÁÉÍÓÚÑ]{2,}
            (?:\s+[A-ZÁÉÍÓÚÑ]{2,}){0,3}
            '''

        return re.findall(pattern, text, re.VERBOSE)

    def detect_emails(self, text: str):
        patron = r'(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}'
        return re.findall(patron, str(text))

    def detect_curp(self, text: str):
        patron = r'\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b'
        return re.findall(patron, str(text).upper())

    def detect_rfc(self, text: str):
        patron = r'\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b'
        return re.findall(patron, str(text).upper())

    def detect_phone_numbers(self, text: str):
        patron = r'\b(?:\+52\s?)?\d{10}\b'
        return re.findall(patron, str(text))

    def detect_bank_accounts(self, text: str):
        patron = r'\b\d{9,18}\b'
        return re.findall(patron, str(text))

    def detect_clabe(self, text: str):
        patron = r'\b\d{18}\b'
        return re.findall(patron, str(text))

    def detect_nss(self, text: str):
        patron = r'\b\d{11}\b'
        return re.findall(patron, str(text))

    def detect_all(self, text: str):
        return {
            "names": self.detect_names(text),
            "emails": self.detect_emails(text),
            "curp": self.detect_curp(text),
            "rfc": self.detect_rfc(text),
            "phones": self.detect_phone_numbers(text),
            #"bank_accounts": self.detect_bank_accounts(text),
            "clabe": self.detect_clabe(text),
            "nss": self.detect_nss(text),
        }
