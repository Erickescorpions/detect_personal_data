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
                "supports": {}
            }

        found_locations.sort(key=lambda x: x[0])

        first_start = found_locations[0][0]
        area = normalized[:first_start].strip()

        # recolectar soportes únicos, en orden
        supports = {}
        for index, (start, _, keyword) in enumerate(found_locations):
            next_support_start = found_locations[index + 1][0] if index + 1 < len(found_locations) else len(normalized)
            support_type = keyword
            support_raw_text = normalized[start:next_support_start].strip()
            if support_type not in supports:
                supports[support_type] = support_raw_text

        return {
            "area": area,
            "supports": supports
        }


if __name__ == "__main__":
    sample_text = "DEPARTAMENTO DE INFORMÁTICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL"
    result = Parser.parse(sample_text)
    print(result)

# Resultados obtenidos
# "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM."
# {'area': 'EN LA SECRETARIA GENERAL AREA SECRETARIAL SOBRE LA', 'supports': {'REPISA': 'REPISA CON NÚMERO DE RESGUARDO 02425095. EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN EN', 'COMPUTADORA': 'COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM.'}}

# DEPARTAMENTO DE INFORMÁTICA, SERVIDOR CENTRAL / ARCHIVERO PRINCIPAL
# -> {'area': 'DEPARTAMENTO DE INFORMÁTICA', 'supports': {'SERVIDOR': 'SERVIDOR CENTRAL', 'ARCHIVERO': 'ARCHIVERO PRINCIPAL'}}S