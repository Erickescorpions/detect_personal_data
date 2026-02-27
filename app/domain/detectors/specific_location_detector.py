from app.domain.models.ig_parsing import SupportMatch
from app.domain.models.Violations import Violation, ViolationDetail
from app.domain.parsing.tokens import PC_BRANDS, FURNITURE, FURNITURE_DESCRIPTORS, SPATIAL_INDICATORS, CLOUD_KEYWORDS, PATH_PATTERNS, INSTITUTIONAL_SYSTEMS
import re


class SpecificLocationDetector:

    def detect_numbers(self, text: str) -> list[str]:
        return re.findall(r'\b\d+\b', text)

    def detect_emails(self, text: str) -> list[str]:
        pattern = r'(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}'
        return re.findall(pattern, text)

    def _detect_from_list(self, text: str, items: list[str]) -> list[str]:
        matches = []
        for item in items:
            pattern = rf"\b{re.escape(item)}\b"
            if re.search(pattern, text, re.IGNORECASE):
                matches.append(item)
        return matches

    def detect_computer_names(self, text: str) -> list[str]:
        return self._detect_from_list(text, PC_BRANDS)

    def detect_cloud_or_paths(self, text: str) -> list[str]:
        matches = []
        matches.extend(self._detect_from_list(text, CLOUD_KEYWORDS))
        for pattern in PATH_PATTERNS:
            found = re.findall(pattern, text, re.IGNORECASE)
            matches.extend(found)

        return matches

    def detect_institutional_systems(self, text: str) -> list[str]:
        return self._detect_from_list(text, INSTITUTIONAL_SYSTEMS)
    
    def detect_furniture_description(self, text: str) -> list[str]:
        furniture_matches = self._detect_from_list(text, FURNITURE)
        descriptor_matches = self._detect_from_list(text, FURNITURE_DESCRIPTORS)

        if furniture_matches and descriptor_matches:
            return furniture_matches + descriptor_matches

        return []

    def detect_spatial_location(self, text: str) -> list[str]:
        return self._detect_from_list(text, SPATIAL_INDICATORS)

    def build_violation(self, vtype: str, message: str, matches: list[str]):
        return ViolationDetail(
            type=vtype,
            message=message,
            matches=matches
        )

    def _check_digital_support(self, raw: str) -> list[ViolationDetail]:
        violations = []

        computer_names = self.detect_computer_names(raw)

        if computer_names:
            violations.append(self.build_violation(
                Violation.UBICACION_ESPECIFICA,
                "Se encontró posible marca de equipo o computadora.",
                computer_names
            ))

        emails = self.detect_emails(raw)

        if emails:
            violations.append(self.build_violation(
                Violation.DATOS_PERSONALES,
                "Se encontró posible dirección de correo electrónico.",
                emails
            ))

        cloud_or_paths = self.detect_cloud_or_paths(raw)
        if cloud_or_paths:
            violations.append(self.build_violation(
                Violation.UBICACION_ESPECIFICA,
                "Se encontró posible ruta o servicio en la nube.",
                cloud_or_paths
            ))

        institutional_systems = self.detect_institutional_systems(raw)
        if institutional_systems:
            violations.append(self.build_violation(
                Violation.UBICACION_ESPECIFICA,
                "Se encontró posible sistema institucional.",
                institutional_systems
            ))

        return violations

    def _check_physical_support(self, raw: str) -> list[ViolationDetail]:
        violations = []

        forniture_matches = self.detect_furniture_description(raw)
        if forniture_matches:
            violations.append(self.build_violation(
                Violation.UBICACION_ESPECIFICA,
                "Se encontró posible descripción de muebles.",
                forniture_matches
            ))

        spatial_matches = self.detect_spatial_location(raw)
        if spatial_matches:
            violations.append(self.build_violation(
                Violation.UBICACION_ESPECIFICA,
                "Se encontró posible ubicación espacial.",
                spatial_matches
            ))

        return violations
    
    def _check_numbers(self, raw: str) -> list[ViolationDetail]:
        violations = []
        numbers = self.detect_numbers(raw)
        if numbers:
            violations.append(self.build_violation(
                Violation.UBICACION_ESPECIFICA,
                "Se encontró posible número de inventario o serie.",
                numbers
        ))
        return violations

    def check(self, text: str) -> list[ViolationDetail] | None:
        if not text:
            return None

        violations = []

        violations.extend(self._check_numbers(text))
        violations.extend(self._check_digital_support(text))
        violations.extend(self._check_physical_support(text))

        return violations