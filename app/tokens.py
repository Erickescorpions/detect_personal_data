
SEPARATORS = [',', '/', '\\', '.']

class SupportCatalog:

    CANONICAL = {
        "ARCHIVERO": "FISICO",
        "ANAQUEL": "FISICO",
        "REPISA": "FISICO",
        "LIBRERO": "FISICO",
        "ESCRITORIO": "FISICO",

        "SERVIDOR": "DIGITAL",
        "EQUIPO DE COMPUTO": "DIGITAL",
        "DISCO DURO": "DIGITAL",
        "SISTEMA": "DIGITAL",
        "CORREO ELECTRÓNICO": "DIGITAL",
        "PÁGINA WEB": "DIGITAL",
        "SERVICIO DE ALMACENAMIENTO EN LA NUBE": "DIGITAL",
    }

    ALIASES = {
        "COMPUTADORA": "EQUIPO DE COMPUTO",
        "LAPTOP": "EQUIPO DE COMPUTO",
        "PC": "EQUIPO DE COMPUTO",
        "DRIVE": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "DROPBOX": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "NEXTCLOUD": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "CREDENZA": "ARCHIVERO",
    }

    @classmethod
    def normalize(cls, support: str) -> str:
        support = support.upper()
        return cls.ALIASES.get(support, support)

    @classmethod
    def type(cls, support: str) -> str:
        canonical = cls.normalize(support)
        return cls.CANONICAL.get(canonical, "DESCONOCIDO")

VALID_SUPPORTS_KEYWORDS = list(SupportCatalog.CANONICAL.keys())

class SupportType:

    supports = {
        "ARCHIVERO": "FISICO",
        "ANAQUEL": "FISICO",
        "REPISA": "FISICO",
        "LIBRERO": "FISICO",
        "CREDENZA": "FISICO",

        "ESCRITORIO": "DIGITAL",
        "EQUIPO DE COMPUTO": "DIGITAL",
        "COMPUTADORA": "DIGITAL",
        "LAPTOP": "DIGITAL",
        "SERVIDOR": "DIGITAL",
        "DISCO DURO": "DIGITAL",
        "SISTEMA": "DIGITAL",
        "CORREO ELECTRÓNICO": "DIGITAL",
        "PÁGINA WEB": "DIGITAL",
        "SERVICIO DE ALMACENAMIENTO EN LA NUBE": "DIGITAL"
    }


    @classmethod
    def type(cls, support):
        return cls.supports.get(support, "DESCONOCIDO")


PC_BRANDS = [
    "DELL", "HP", "HEWLETT PACKARD", "LENOVO", "ACER", "ASUS",
    "TOSHIBA", "APPLE", "SAMSUNG", "MSI", "IBM", "COMPAQ",
    "HUAWEI", "SONY", "FUJITSU", "PANASONIC", "LG",
    "GATEWAY", "ALIENWARE", "RAZER", "VAIO", "MICROSOFT"
]
