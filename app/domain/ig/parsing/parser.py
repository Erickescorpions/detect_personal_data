import re
from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS, SupportCatalog
import re
import difflib
from app.domain.ig.models.ig_parsing import ParseResult, SupportMatch

import logging

logger = logging.getLogger(__name__)


class Parser:
    """
    Clase encargada de parsear la columna "UBICACION" del inventario general,
    para extraer el área productora y los soportes donde se encuentran resguardados los documentos.

    La estructura de la ubicacion establecida en los ICCA indica que:
    [Área productora], [Soporte 1], [Soporte 2], ..., [Soporte N]

    1. Área productora: Es el área que produce los documentos y es responsable de su resguardo.
    2. Soportes: Son los lugares físicos o digitales donde se resguardan los documentos. Pueden ser muebles, servidores, cajas, etc.
    3. Fragmentos de análisis: Son partes del texto que no se pudieron clasificar como área productora o soporte, y que pueden contener información adicional relevante.
    """

    def parse(self, text: str, catalog_areas=None) -> ParseResult:
        if catalog_areas is None:
            catalog_areas = []

        protected_text, replacements = self._protect_patterns(text)
        tokens = self._tokenize(protected_text)
        tokens = self._restore_patterns(tokens, replacements)
        idx_area_found, area, pos = self._detect_area_in_tokens(tokens, catalog_areas)
        errors = self._validate(area, idx_area_found, pos)
        self._remove_area_from_tokens(tokens, area, idx_area_found)
        supports, fragments = self._extract_supports(tokens)

        return ParseResult(
            area=area,
            supports=supports,
            errors=errors,
            tokens=tokens,
        )

    def _validate(self, area, idx_area_found, pos):
        if not area:
            return []

        errors = []

        if pos > 0:
            errors.append("El área productora debe aparecer al inicio del texto")
        if idx_area_found > 0:
            errors.append("El área productora debe aparecer antes que los soportes")

        return errors

    def _remove_area_from_tokens(self, tokens, area, idx_area_found):
        if not area or idx_area_found == -1:
            return tokens

        pattern = re.compile(
            rf"(?<!\S){re.escape(area)}(?!\S)",
            re.IGNORECASE,
        )
        tokens[idx_area_found] = pattern.sub("", tokens[idx_area_found])

        if tokens[idx_area_found] == "":
            tokens.pop(idx_area_found)

        return tokens

    def _tokenize(self, text: str) -> list[str]:
        tokens = re.split("|".join(map(re.escape, SEPARATORS)), text)
        return [token.strip() for token in tokens if token.strip()]

    def _protect_patterns(self, text):
        patterns = [
            r"https?://\S+",
            r"(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}",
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

    def _restore_patterns(self, tokens, replacements):
        def restore_token(token):
            for placeholder, original in replacements.items():
                token = token.replace(placeholder, original)
            return token

        return [restore_token(token) for token in tokens]

    def _detect_area_in_text(self, text, catalog_areas):
        text_upper = text.upper()

        for area in sorted(catalog_areas, key=len, reverse=True):
            if area.upper() in text_upper:
                return area

        best_match = None

        for area in catalog_areas:
            ratio = difflib.SequenceMatcher(None, text_upper, area.upper()).ratio()

            if best_match is None or ratio > best_match[0]:
                best_match = (ratio, area)

        if best_match and best_match[0] >= 0.6:
            return best_match[1]

        return None

    def _detect_area_in_tokens(self, tokens, catalog_areas):
        for idx, token in enumerate(tokens):
            token_upper = token.upper()

            for area in sorted(catalog_areas, key=len, reverse=True):
                pos = token_upper.find(area.upper())

                if pos != -1:
                    return idx, area, pos

        return -1, None, -1

    def _extract_supports(self, tokens):
        supports = []
        seen = set()
        fragments = []

        for token in tokens:
            if token == "":
                continue

            found = self._find_support_keywords(token)

            if not found:
                fragments.append(token)
                continue

            matches = self._build_supports_from_token(token, found)

            for match in matches:
                if match.canonical not in seen:
                    supports.append(match)
                    seen.add(match.canonical)

        return supports, fragments

    def _find_support_keywords(self, token):
        found = []

        ordered_keywords = sorted(VALID_SUPPORTS_KEYWORDS, key=len, reverse=True)

        occupied_ranges = []

        for keyword in ordered_keywords:

            pattern = rf"(?<![A-ZÁÉÍÓÚÑ0-9]){re.escape(keyword)}(?![A-ZÁÉÍÓÚÑ0-9])"

            for match in re.finditer(pattern, token):
                start = match.start()
                end = match.end()

                overlap = any(
                    not (end <= r_start or start >= r_end)
                    for r_start, r_end in occupied_ranges
                )

                if overlap:
                    continue

                found.append({"keyword": keyword, "start": start})

                occupied_ranges.append((start, end))

        return sorted(found, key=lambda x: x["start"])

    def _build_supports_from_token(self, token, found_keywords):
        matches = []

        for i, found in enumerate(found_keywords):
            canonical = SupportCatalog.normalize(found["keyword"])
            category = SupportCatalog.type(canonical)

            start = found["start"]
            end = (
                found_keywords[i + 1]["start"]
                if i + 1 < len(found_keywords)
                else len(token)
            )

            raw = token[start:end].strip()

            matches.append(
                SupportMatch(canonical=canonical, category=category, raw=raw)
            )

        return matches
