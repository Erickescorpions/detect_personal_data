from tokens import SEPARATORS
from tokens import VALID_LOCATION_KEYWORDS
import re

from tokens import SEPARATORS, VALID_LOCATION_KEYWORDS
import re

class Parser:

    @staticmethod
    def parse(text: str):
        tokens = re.split('|'.join(map(re.escape, SEPARATORS)), text)
        tokens = [token.strip() for token in tokens if token.strip()]

        normalized = ' '.join(tokens)

        found_locations = []
        for keyword in VALID_LOCATION_KEYWORDS:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            for match in re.finditer(pattern, normalized, re.IGNORECASE):
                found_locations.append((match.start(), match.end(), keyword))

        if not found_locations:
            return {
                "area": normalized.strip(),
                "supports": []
            }

        found_locations.sort(key=lambda x: x[0])

        first_start = found_locations[0][0]
        area = normalized[:first_start].strip()

        # recolectar soportes únicos, en orden
        supports = []
        for index, (start, end, keyword) in enumerate(found_locations):
            next_support_start = found_locations[index + 1][0] if index + 1 < len(found_locations) else len(normalized)
            support = normalized[start:next_support_start].strip()
            supports.append(support)

        return {
            "area": area,
            "supports": supports
        }


if __name__ == "__main__":
    sample_text = "ARCHIVERO REPISA SISTEMA"
    result = Parser.parse(sample_text)
    print(result)

# Ejemplos de uso:
# DEPARTAMENTO DE INFORMÁTICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL
# -> {'area': 'DEPARTAMENTO DE INFORMÁTICA', 'supports': ['SERVIDOR CENTRAL', 'ARCHIVERO PRINCIPAL']}

# "AREA ARCHIVERO REPISA SISTEMA"
# → {'area': 'AREA', 'supports': ['ARCHIVERO', 'REPISA', 'SISTEMA']}

# "AREA, REPISA EQUIPO DE COMPUTO"
# → {'area': 'AREA', 'supports': ['REPISA', 'EQUIPO DE COMPUTO']}

# "ARCHIVERO REPISA SISTEMA"
# → {'area': '', 'supports': ['ARCHIVERO', 'REPISA', 'SISTEMA']}
