import re
from app.domain.detectors.shared.email_detector import EmailDetector
from app.domain.detectors.shared.curp_detector import CurpDetector
from app.domain.detectors.shared.rfc_detector import RFCDetector
from app.domain.detectors.shared.phone_detector import PhoneDetector
from app.domain.detectors.shared.clabe_detector import ClabeDetector
from app.domain.detectors.shared.nss_detector import NSSDetector
from app.domain.detectors.shared.path_detector import PathDetector
from app.domain.detectors.shared.institutional_system_detector import InstitutionalSystemDetector

class PersonalDataDetector:
    def __init__(self):

        self.email_detector = EmailDetector()
        self.curp_detector = CurpDetector()
        self.rfc_detector = RFCDetector()
        self.phone_detector = PhoneDetector()
        self.clabe_detector = ClabeDetector()
        self.nss_detector = NSSDetector()
        self.path_detector = PathDetector()
        self.system_detector = InstitutionalSystemDetector()
    
    def detect_names(self, text: str):
        # Patrón que requiere título profesional al inicio
        pattern = r'''
            \b
            (?:DR|DRA|MTRO|MTRA|ING|LIC|PROF|SR|SRA|SRTA|ARQ|PSIC)\.?
            \s+
            [A-ZÁÉÍÓÚÑ]{2,}
            (?:\s+[A-ZÁÉÍÓÚÑ]{2,}){0,3}
            '''

        return re.findall(pattern, text, re.VERBOSE)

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

    def detect_institutional_systems(self, text: str) -> list[str]:
        return self.system_detector.detect(text)

    def detect_cloud_or_paths(self, text: str) -> list[str]:
        return self.path_detector.detect(text)

    def detect_all(self, text: str):
        return {
            "names": self.detect_names(text),
            "emails": self.detect_emails(text),
            "curp": self.detect_curp(text),
            "rfc": self.detect_rfc(text),
            # "phones": self.detect_phone_numbers(text), # desactivados temporalmente
            # "clabe": self.detect_clabe(text), # desactivados temporalmente
            # "nss": self.detect_nss(text), # desactivados temporalmente
            "systems": self.detect_institutional_systems(text),
            "cloud": self.detect_cloud_or_paths(text)
        }
