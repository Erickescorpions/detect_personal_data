import re

from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS, SupportCatalog
import re
import difflib
from sentence_transformers import SentenceTransformer, util


class Parser:

    def __init__(self, model: SentenceTransformer):
        self.model = model

    def _detect_area(self, tokens=[], catalog_areas=[]) -> tuple[int, str]:
        if catalog_areas == []:
            return -1, ""

        # paso 1: localizar el area
        # de los tokens buscamos si alguno es un area del catalogo
        for i, token in enumerate(tokens):
            for area in catalog_areas:
                ratio = difflib.SequenceMatcher(
                    None, token.upper(), area.upper()).ratio()
                if ratio > 0.8:
                    return i, area

        return -1, ""

    def parse(self, text: str, catalog_areas=[]):
        result = {}

        tokens = re.split('|'.join(map(re.escape, SEPARATORS)), text)
        tokens = [token.strip() for token in tokens if token.strip()]

        # Detectamos el area productora
        area_idx, area = self._detect_area(tokens, catalog_areas) 

        if area_idx != -1:
            del tokens[area_idx]

        # Buscamos si en los tokens hay similitud con los soportes
        supports = []
        analysis_fragments = []

        for token in tokens:
            found_support = None

            for keyword in VALID_SUPPORTS_KEYWORDS:
                if keyword in token:
                    found_support = keyword
                    break

            if found_support:
                canonical = SupportCatalog.normalize(found_support)
                category = SupportCatalog.type(canonical)

                supports.append({
                    "canonical": canonical,
                    "category": category,
                    "raw": token
                })
            else:
                analysis_fragments.append(token)


        # construimos la salida
        result['area'] = area
        result['supports'] = supports
        result['analysis_fragments'] = analysis_fragments

        return result
