import re

from .tokens import SEPARATORS, VALID_SUPPORTS_KEYWORDS, SupportCatalog
import re
import difflib
from app.domain.models.ig_parsing import ParseResult, SupportMatch

class Parser:

    def parse(self, text: str, catalog_areas=None) -> ParseResult:
        if catalog_areas is None:
            catalog_areas = []

        protected_text, replacements = self._protect_patterns(text)

        tokens = self._tokenize(protected_text)
        tokens = self._restore_tokens(tokens, replacements)

        area_idx, area = self._detect_area(tokens, catalog_areas)

        if area_idx != -1:
            del tokens[area_idx]

        text_without_area = " ".join(tokens)
        supports, fragments = self._extract_supports(tokens)

        return ParseResult(
            area=area,
            supports=supports,
            analysis_fragments=fragments,
            text_without_area=text_without_area
        )

    
    def _tokenize(self, text: str) -> list[str]:
        tokens = re.split('|'.join(map(re.escape, SEPARATORS)), text)
        return [token.strip() for token in tokens if token.strip()]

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


    def _restore_tokens(self, tokens, replacements):
        return [
            self._restore_patterns(token, replacements)
            for token in tokens
        ]
    
    def _restore_patterns(self, token, replacements):
        for placeholder, original in replacements.items():
            token = token.replace(placeholder, original)
        return token
    
    def _detect_area(self, tokens=None, catalog_areas=None) -> tuple[int, str]:
        if not tokens or not catalog_areas:
            return -1, None

        best_match = None

        # de las areas localizadas buscamos la mejor coincidencia
        for i, token in enumerate(tokens):
            for area in catalog_areas:
                ratio = difflib.SequenceMatcher(
                    None,
                    token.upper(),
                    area.upper()
                ).ratio()

                if best_match is None or ratio > best_match[0]:
                    best_match = (ratio, i, area)

        if best_match:
            if best_match[0] < 0.6:
                return -1, None
            
            return best_match[1], best_match[2]

        return -1, None
    
    def _extract_supports(self, tokens):
        supports = []
        fragments = []

        for token in tokens:
            found = self._find_support_keywords(token)

            if not found:
                fragments.append(token)
                continue

            supports.extend(self._build_supports_from_token(token, found))

        return supports, fragments
    
    def _find_support_keywords(self, token):
        found = []

        ordered_keywords = sorted(
            VALID_SUPPORTS_KEYWORDS,
            key=len,
            reverse=True
        )

        occupied_ranges = []

        for keyword in ordered_keywords:
            idx = token.find(keyword)

            if idx == -1:
                continue

            start = idx
            end = idx + len(keyword)

            overlap = any(
                not (end <= r_start or start >= r_end)
                for r_start, r_end in occupied_ranges
            )
            
            if not overlap:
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
                SupportMatch(
                    canonical=canonical,
                    category=category,
                    raw=raw
                )
            )

        return matches
