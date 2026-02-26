from app.domain.models.ig_parsing import SupportMatch
from app.domain.models.Violations import Violation
from app.domain.parsing.tokens import PC_BRANDS, FURNITURE, FURNITURE_DESCRIPTORS, SPATIAL_INDICATORS, CLOUD_KEYWORDS, PATH_PATTERNS, INSTITUTIONAL_SYSTEMS
import re

class SpecificLocationDetector:

    def detect_numbers(self, text: str) -> bool:
        return bool(re.search(r'\b\d+\b', text))

    def detect_emails(self, text: str) -> bool:
        pattern = r'(?!\.)[A-Za-z0-9._%+-]{1,64}(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}'
        return bool(re.search(pattern, text))

    def detect_computer_names(self, text: str) -> bool:
        upper = text.upper()
        return any(brand in upper for brand in PC_BRANDS)

    def detect_furniture_description(self, text: str) -> bool:
        has_furniture = any(f in text for f in FURNITURE)
        has_descriptor = any(d in text for d in FURNITURE_DESCRIPTORS)
        return has_furniture and has_descriptor

    def detect_spatial_location(self, text: str) -> bool:
        return any(ind in text for ind in SPATIAL_INDICATORS)

    def detect_cloud_or_paths(self, text: str) -> bool:
        if any(c in text for c in CLOUD_KEYWORDS):
            return True
        return any(re.search(p, text) for p in PATH_PATTERNS)

    def detect_institutional_systems(self, text: str) -> bool:
        for system in INSTITUTIONAL_SYSTEMS:
            pattern = rf"\b{re.escape(system)}\b"
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def check_support(self, support: SupportMatch) -> str | None:
        """
        Evalúa un soporte archivístico individual para detectar violaciones
        relacionadas con la descripción de su ubicación.

        La función analiza el texto original del soporte ("raw") y su categoría
        ("FISICO" o "DIGITAL"), aplicando reglas explícitas para identificar
        descripciones que permitan localizar el soporte de manera específica,
        como números de inventario, marcas de equipo, muebles detallados,
        rutas, URLs o servicios en la nube.

        Parameters
        ----------
        support : dict
            Soporte normalizado generado por el parser, con las claves:
            - canonical (str)
            - category (str)
            - raw (str)

        Returns
        -------
        str | None
            Retorna Violation.UBICACION_ESPECIFICA, Violation.DATOS_PERSONALES
            o None si no se detecta ninguna violación.
        """

        raw = support.raw
        category = support.category

        if not raw:
            return None

        # Números (inventario, serie, resguardo)
        if self.detect_numbers(raw):
            return Violation.UBICACION_ESPECIFICA

        # DIGITAL
        if category == "DIGITAL":
            if self.detect_computer_names(raw):
                return Violation.UBICACION_ESPECIFICA

            if self.detect_emails(raw):
                return Violation.DATOS_PERSONALES

            if self.detect_cloud_or_paths(raw):
                return Violation.UBICACION_ESPECIFICA

            if self.detect_institutional_systems(raw):
                return Violation.UBICACION_ESPECIFICA

        # FISICO
        if category == "FISICO":
            if self.detect_furniture_description(raw):
                return Violation.UBICACION_ESPECIFICA

            if self.detect_spatial_location(raw):
                return Violation.UBICACION_ESPECIFICA

        return None

    def check_fragment(self, fragment: str) -> str | None:
        """
        Evalúa un fragmento de texto para detectar violaciones
        relacionadas con la descripción de su ubicación.

        Parameters
        ----------
        fragment : str
            Fragmento de texto normalizado generado por el parser:

        Returns
        -------
        str | None
            Retorna Violation.UBICACION_ESPECIFICA, Violation.DATOS_PERSONALES
            o None si no se detecta ninguna violación.
        """

        # Al no saber la categoria, hacemos pruebas de todo
        if self.detect_numbers(fragment):
            return Violation.UBICACION_ESPECIFICA
        if self.detect_computer_names(fragment):
            return Violation.UBICACION_ESPECIFICA
        if self.detect_emails(fragment):
            return Violation.DATOS_PERSONALES
        if self.detect_cloud_or_paths(fragment):
            return Violation.UBICACION_ESPECIFICA
        if self.detect_furniture_description(fragment):
            return Violation.UBICACION_ESPECIFICA
        if self.detect_spatial_location(fragment):
            return Violation.UBICACION_ESPECIFICA
        if self.detect_institutional_systems(fragment):
            return Violation.UBICACION_ESPECIFICA

        return None

    def check_observation(self, observation: str) -> list[str] | None:
        violations = []
        
        if self.detect_numbers(observation):
            violations.append(Violation.UBICACION_ESPECIFICA)
        if self.detect_computer_names(observation):
            violations.append(Violation.UBICACION_ESPECIFICA)   
        if self.detect_emails(observation):
            violations.append(Violation.DATOS_PERSONALES)       
        if self.detect_cloud_or_paths(observation):
            violations.append(Violation.UBICACION_ESPECIFICA)   
        if self.detect_furniture_description(observation):
            violations.append(Violation.UBICACION_ESPECIFICA)
        if self.detect_spatial_location(observation):
            violations.append(Violation.UBICACION_ESPECIFICA)
        if self.detect_institutional_systems(observation):
            violations.append(Violation.UBICACION_ESPECIFICA)

        return violations if violations else None
