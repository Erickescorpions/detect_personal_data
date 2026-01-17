import re

from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS
import re
import difflib
from sentence_transformers import SentenceTransformer, util


class Parser:

    def __init__(self, model):
        self.model = model

    @staticmethod
    def parse(text: str, catalog_areas=[]):
        tokens = re.split('|'.join(map(re.escape, SEPARATORS)), text)
        tokens = [token.strip() for token in tokens if token.strip()]
        print(tokens)

        area_found = None
        index_found = -1

        # paso 1: localizar el area
        # de los tokens buscamos si alguno es un area del catalogo
        for i, token in enumerate(tokens):
            for area in catalog_areas:
                ratio = difflib.SequenceMatcher(
                    None, token.upper(), area.upper()).ratio()
                if ratio > 0.8:
                    area_found = area
                    index_found = i
                    break

        if area_found:
            area = area_found
            del tokens[index_found]

        # paso 2: buscar todos los tipos de soporte disponibles
        for support in VALID_SUPPORTS_KEYWORDS:
            

        return None


if __name__ == "__main__":
    sample_text = "DEPARTAMENTO DE INFORMÁTICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL"
    result = Parser.parse(sample_text)
    print(result)

# Resultados obtenidos
# "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
# {'area': 'EN LA SECRETARIA GENERAL AREA SECRETARIAL SOBRE LA', 'supports': {'REPISA': 'REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN EN', 'COMPUTADORA': 'COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM.'}}

# DEPARTAMENTO DE INFORMÁTICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL
# -> {'area': 'DEPARTAMENTO DE INFORMÁTICA', 'supports': {'SERVIDOR': 'SERVIDOR CENTRAL', 'ARCHIVERO': 'ARCHIVERO PRINCIPAL'}}
