import re
from app.domain.detectors.shared.clabe_detector import ClabeDetector
from app.domain.detectors.shared.curp_detector import CurpDetector
from app.domain.detectors.shared.email_detector import EmailDetector
from app.domain.detectors.shared.nss_detector import NSSDetector
from app.domain.detectors.shared.phone_detector import PhoneDetector
from app.domain.detectors.shared.rfc_detector import RFCDetector
from app.domain.models.detection_result import DetectionResult
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity

from app.domain.catalogs.persons import (
    COMMON_NAMES,
    COMMON_SURNAMES,
    ACADEMIC_TITLES,
    NAME_CONNECTORS,
)


class PersonalDataDetector:
    def __init__(self):
        self.email_detector = EmailDetector()
        self.curp_detector = CurpDetector()
        self.rfc_detector = RFCDetector()
        self.phone_detector = PhoneDetector()
        self.clabe_detector = ClabeDetector()
        self.nss_detector = NSSDetector()

    def is_person_name(self, candidate: str) -> bool:
        tokens = candidate.split()

        # quitamos títulos
        if tokens and tokens[0] in ACADEMIC_TITLES:
            tokens = tokens[1:]

        # ignoramos conectores
        filtered_tokens = [token for token in tokens if token not in NAME_CONNECTORS]

        nombre_count = sum(1 for token in filtered_tokens if token in COMMON_NAMES)

        apellido_count = sum(1 for token in filtered_tokens if token in COMMON_SURNAMES)

        return nombre_count >= 1 and apellido_count >= 1

    def normalize_person_name(self, candidate: str) -> str | None:
        tokens = candidate.split()

        filtered = [token for token in tokens if token not in NAME_CONNECTORS]

        if len(filtered) < 2:
            return None

        if filtered[0] not in COMMON_NAMES:
            return None

        valid_tokens = [filtered[0]]
        found_surname = False

        for token in filtered[1:]:

            if token in COMMON_NAMES:
                valid_tokens.append(token)

            elif token in COMMON_SURNAMES:
                valid_tokens.append(token)
                found_surname = True

            else:
                break

        if not found_surname and len(valid_tokens) == 1:
            return None

        return " ".join(valid_tokens)

    def detect_names(self, text: str) -> list[str]:
        name_pattern = "|".join(
            re.escape(x) for x in sorted(COMMON_NAMES, key=len, reverse=True)
        )

        pattern = rf"""
            (?:{name_pattern})
            (?:\s+[A-ZÁÉÍÓÚÑ]+){{1,5}}
            """

        matches = [m.group(0) for m in re.finditer(pattern, text, re.VERBOSE)]
        results = []
        for match in matches:
            candidate = " ".join(match.split())
            normalized = self.normalize_person_name(candidate)
            if normalized:
                results.append(normalized)

        return list(dict.fromkeys(results))

    def detect_emails(self, text: str):
        return self.email_detector.detect(text)

    def detect_curp(self, text: str):
        return self.curp_detector.detect(text)

    def detect_rfc(self, text: str):
        return self.rfc_detector.detect(text)

    def detect_phone_numbers(self, text: str):
        return self.phone_detector.detect(text)

    def detect_clabe(self, text: str):
        return self.clabe_detector.detect(text)

    def detect_nss(self, text: str):
        return self.nss_detector.detect(text)

    def detect_all(self, text: str) -> list[DetectionResult]:

        names = self.detect_names(text)
        emails = self.detect_emails(text)
        curps = self.detect_curp(text)
        rfcs = self.detect_rfc(text)

        detections = []
        if names:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_CONFIDENCIAL,
                    matches=names,
                    severity=Severity.LOW,
                    message="Se detectaron posibles nombres de personas, se recomienda abreviar esta información.",
                )
            )
        if emails:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_CONFIDENCIAL,
                    matches=emails,
                    severity=Severity.HIGH,
                    message="Se detectaron direcciones de correo electrónico, se recomienda eliminar esta información.",
                )
            )
        if curps:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_CONFIDENCIAL,
                    matches=curps,
                    severity=Severity.HIGH,
                    message="Se detectaron CURP, se recomienda eliminar esta información.",
                )
            )
        if rfcs:
            detections.append(
                DetectionResult(
                    type=FindingType.INFORMACION_CONFIDENCIAL,
                    matches=rfcs,
                    severity=Severity.MEDIUM,
                    message="Se detectaron RFC, se recomienda eliminar esta información.",
                )
            )

        return detections
