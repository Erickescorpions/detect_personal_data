
SEPARATORS = [',', '/', '\\', '.']
PC_BRANDS = [
    "DELL", "HP", "HEWLETT PACKARD", "LENOVO", "ACER", "ASUS",
    "TOSHIBA", "APPLE", "SAMSUNG", "MSI", "IBM", "COMPAQ",
    "HUAWEI", "SONY", "FUJITSU", "PANASONIC", "LG",
    "GATEWAY", "ALIENWARE", "RAZER", "VAIO", "MICROSOFT"
]

FURNITURE = [
    "ARCHIVERO", "GAVETA", "CAJON", "CAJON",
    "ESTANTE", "LOCKER", "GABINETE", "MUEBLE"
]

FURNITURE_DESCRIPTORS = [
    "METALICO", "METALICO", "MADERA", "GRIS",
    "NEGRO", "BLANCO", "PESADO", "GRANDE", "CHICO"
]

SPATIAL_INDICATORS = [
    "PISO", "PLANTA", "EDIFICIO", "ALA",
    "OFICINA", "NIVEL", "PASILLO"
]

CLOUD_KEYWORDS = [
    "DRIVE", "GOOGLE DRIVE", "ONEDRIVE",
    "DROPBOX", "NUBE", "CLOUD", "OWN CLOUD"
]

PATH_PATTERNS = [
    r"[A-Z]:\\",        # Windows
    r"/[A-Za-z0-9_/]+", # Linux / Unix
    r"https?://"
]


class SupportCatalog:
    CANONICAL = {
        "ARCHIVERO": "FISICO",
        "ANAQUEL": "FISICO",
        "REPISA": "FISICO",
        "LIBRERO": "FISICO",
        "ESCRITORIO": "FISICO",
        "CAJON": "FISICO",
        "GAVETA": "FISICO",
        "ARMARIO": "FISICO",
        "ESTANTE": "FISICO",
        "ESCRITORIO": "FISICO",
        "CREDENZA": "FISICO",

        "SERVIDOR": "DIGITAL",
        "COMPUTADORA": "DIGITAL",
        "LAPTOP": "DIGITAL",
        "PC": "DIGITAL",
        "EQUIPO DE COMPUTO": "DIGITAL",
        "DISCO DURO": "DIGITAL",
        "SISTEMA": "DIGITAL",
        "CORREO ELECTRONICO": "DIGITAL",
        "PAGINA WEB": "DIGITAL",
        "SERVICIO DE ALMACENAMIENTO EN LA NUBE": "DIGITAL",
        "DRIVE": "DIGITAL",
        "ONEDRIVE": "DIGITAL",
        "DROPBOX": "DIGITAL",
        "NEXTCLOUD": "DIGITAL",
        "OWN CLOUD": "DIGITAL",
        "CLOUD": "DIGITAL",
        "GOOGLE DRIVE": "DIGITAL",
        "GOOGLE": "DIGITAL",
        "GOOGLE CLOUD": "DIGITAL",
    }

    ALIASES = {
        "CREDENZA": "ARCHIVERO",

        "COMPUTADORA": "EQUIPO DE COMPUTO",
        "LAPTOP": "EQUIPO DE COMPUTO",
        "PC": "EQUIPO DE COMPUTO",
        "DRIVE": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "DROPBOX": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "NEXTCLOUD": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "OWN CLOUD": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "CLOUD": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "GOOGLE DRIVE": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "GOOGLE": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "GOOGLE CLOUD": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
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

