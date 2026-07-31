import re

from numpy import full

from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS, SupportCatalog
import re
import difflib
from app.domain.models.ig_parsing import ParseResult, SupportMatch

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
        tokens = self._restore_tokens(tokens, replacements)

        idx_area_found, area = self._detect_area_in_tokens(tokens, catalog_areas)

        if idx_area_found != -1:
            pattern = re.compile(
                rf"(?<!\S){re.escape(area)}(?!\S)",
                re.IGNORECASE,
            )
            tokens[idx_area_found] = pattern.sub("", tokens[idx_area_found])

            if tokens[idx_area_found] == "":
                tokens.pop(idx_area_found)

        supports, fragments = self._extract_supports(tokens)

        errors = []

        if area:
            area_pos = text.find(area.upper())

            # buscar primer soporte encontrado en texto
            support_positions = [text.find(s.raw.upper()) for s in supports if s.raw]

            support_positions = [p for p in support_positions if p != -1]

            if support_positions:
                first_support_pos = min(support_positions)

                if first_support_pos < area_pos:
                    errors.append(
                        "El área productora debe aparecer antes que los soportes"
                    )

        if area and supports:
            if "," not in text:
                errors.append(
                    "Debe existir una coma para separar el área productora de los soportes"
                )

        print(f"Tokens: {tokens}")
        print(f"Area: {area}")
        print(f"Supports: {supports}")

        return ParseResult(
            area=area,
            supports=supports,
            errors=errors,
            # analysis_fragments=fragments,
            tokens=tokens,
        )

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

    def _restore_tokens(self, tokens, replacements):
        return [self._restore_patterns(token, replacements) for token in tokens]

    def _restore_patterns(self, token, replacements):
        for placeholder, original in replacements.items():
            token = token.replace(placeholder, original)
        return token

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

    def _detect_area_in_tokens(
        self, tokens, catalog_areas
    ) -> tuple[int, str] | tuple[int, None]:
        for idx, token in enumerate(tokens):
            for area in catalog_areas:
                if area == token:
                    return idx, token

        best_match = None

        for idx, token in enumerate(tokens):

            token = " ".join(token.split())

            for area in catalog_areas:

                ratio = difflib.SequenceMatcher(None, token, area).ratio()

                if best_match is None or ratio > best_match[0]:
                    best_match = (ratio, area)

        if best_match and best_match[0] >= 0.9:
            return idx, best_match[1]

        return -1, None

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
