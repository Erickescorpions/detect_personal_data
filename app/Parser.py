import re

from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS, SupportCatalog
import re
import difflib


class Parser:
    def _detect_area(self, tokens=None, catalog_areas=None) -> tuple[int, str]:
        if not tokens or not catalog_areas:
            return -1, None

        best_match = None

        for i, token in enumerate(tokens):
            for area in catalog_areas:
                ratio = difflib.SequenceMatcher(
                    None,
                    token.upper(),
                    area.upper()
                ).ratio()

                if best_match is None or ratio > best_match[0]:
                    best_match = (ratio, i, area)

        # 🔥 Aquí estaba tu error
        if best_match:
            return best_match[1], best_match[2]

        return -1, None

    def _protect_patterns(self, text):
        patterns = [
            r'https?://\S+',
            r'(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}',
        ]

        protected = text
        replacements = {}

        counter = 0
        for pattern in patterns:
            for match in re.findall(pattern, protected):
                placeholder = f"__PROTECTED_{counter}__"
                replacements[placeholder] = match
                protected = protected.replace(match, placeholder)
                counter += 1

        return protected, replacements

    def _restore_patterns(self, token, replacements):
        for placeholder, original in replacements.items():
            token = token.replace(placeholder, original)
        return token

    def parse(self, text: str, catalog_areas=[]):
        result = {}
        protected_text, replacements = self._protect_patterns(text)
        tokens = re.split('|'.join(map(re.escape, SEPARATORS)), protected_text)
        tokens = [token.strip() for token in tokens if token.strip()]
        tokens = [
            self._restore_patterns(token, replacements)
            for token in tokens
        ]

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
                    canonical = SupportCatalog.normalize(
                        found_support["keyword"])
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
