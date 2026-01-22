import re

from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS, SupportCatalog
import re
import difflib

class Parser:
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
            found_supports = []

            for keyword in VALID_SUPPORTS_KEYWORDS:
                idx = token.find(keyword)
                if idx != -1:
                    found_supports.append({
                        "keyword": keyword,
                        "start": idx
                    })

            found_supports.sort(key=lambda x: x["start"])

            if found_supports:
                for i, found_support in enumerate(found_supports):
                    canonical = SupportCatalog.normalize(found_support["keyword"])
                    category = SupportCatalog.type(canonical)
                    start = found_support["start"]

                    if i + 1 < len(found_supports):
                        end = found_supports[i + 1]["start"]
                    else:
                        end = len(token)

                    raw = token[start:end].strip()

                    supports.append({
                        "canonical": canonical,
                        "category": category,
                        "raw": raw
                    })
            else:
                analysis_fragments.append(token)

        # construimos la salida
        result['area'] = area
        result['supports'] = supports
        result['analysis_fragments'] = analysis_fragments

        return result
