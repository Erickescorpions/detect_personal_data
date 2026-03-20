
SEPARATORS = [',', '/', '\\', '.', ';']
PC_BRANDS = [
    "DELL", "HP", "HEWLETT PACKARD", "LENOVO", "ACER", "ASUS",
    "TOSHIBA", "APPLE", "SAMSUNG", "MSI", "IBM", "COMPAQ",
    "HUAWEI", "SONY", "FUJITSU", "PANASONIC", "LG",
    "GATEWAY", "ALIENWARE", "RAZER", "VAIO", "MICROSOFT"
]

CLOUD_KEYWORDS = [
    "DRIVE", "GOOGLE DRIVE", "ONEDRIVE", "DROPBOX", "OWN CLOUD", "NEXTCLOUD"
]

PATH_PATTERNS = [
    r"[A-Z]:\\[^\s]*",
    r"https?://[^\s]+",
    r"www\.[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    r"\b[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
]

FURNITURE = [
    "ANAQUEL", "ARCHIVERO", "ARMARIO", "CAJA", "CAJON", "CREDENZA", "CUBICULO",
    "ESCRITORIO", "ESTANTE", "GAVETA", "LIBRERO", "LOCKER", "REPISA", "MUEBLE",
    "REVISTERO", "MESA", "GABINETE"
]

FURNITURE_DESCRIPTORS = [
    # materiales
    "METALICO", "MADERA", "PLASTICO",
    # colores
    "GRIS", "NEGRO", "BLANCO", "ROJO", "AZUL", "VERDE", "AMARILLO",
    "ANARANJADO", "CAFE", "COLORIDO", "CLARO", "OSCURO"
    # tamaños y pesos
    "PESADO", "GRANDE", "MEDIANO", "CHICO", "PEQUEÑO", "LIGERO",
]

SPATIAL_INDICATORS = [
    # lugares comunes
    "SALA", "CUARTO", "BODEGA", "ARCHIVO", "PISO", "PLANTA",
    "EDIFICIO", "ALA", "OFICINA", "NIVEL", "PASILLO",

    # preposiciones y adverbios de lugar
    "DENTRO", "FUERA", "ARRIBA", "ABAJO", "SOBRE", "BAJO",
    "AL LADO", "CERCANO", "LEJOS", "DELANTE", "DETRAS", "ENTRE"
]

INSTITUTIONAL_SYSTEMS = [
    "SICOP", "SISTEMA INTEGRAL DE CONTROL PATRIMONIAL",
    "SIC", "SISTEMA INSTITUCIONAL DE COMPRAS"
]


class SupportCatalog:
    CANONICAL = {
        "ANAQUEL": "FISICO",
        "ARCHIVERO": "FISICO",
        "ARMARIO": "FISICO",
        "CAJA": "FISICO",
        "CAJON": "FISICO",
        "CREDENZA": "FISICO",
        "CUBICULO": "FISICO",
        "ESCRITORIO": "FISICO",
        "ESTANTE": "FISICO",
        "GAVETA": "FISICO",
        "LIBRERO": "FISICO",
        "LOCKER": "FISICO",
        "REPISA": "FISICO",
        "MUEBLE": "FISICO",
        "REVISTERO": "FISICO",
        "MESA": "FISICO",
        "GABINETE": "FISICO",
        "ENTREPAÑO": "FISICO",

        "COMPUTADORA": "DIGITAL",
        "DISCO DURO": "DIGITAL",
        "DISCO SOLIDO": "DIGITAL",
        "EQUIPO DE COMPUTO": "DIGITAL",
        "LAPTOP": "DIGITAL",
        "MEMORIA USB": "DIGITAL",
        "PC": "DIGITAL",
        "SERVIDOR": "DIGITAL",
        "SSD": "DIGITAL",
        "USB": "DIGITAL",

        "SISTEMA": "DIGITAL",
        "CORREO ELECTRONICO": "DIGITAL",
        "CORREO": "DIGITAL",
        "EMAIL": "DIGITAL",
        "PAGINA WEB": "DIGITAL",
        "SERVICIO DE ALMACENAMIENTO EN LA NUBE": "DIGITAL",
        "ALMACENAMIENTO EN LA NUBE": "DIGITAL",
        "NUBE": "DIGITAL",
        "DRIVE": "DIGITAL",
        "ONEDRIVE": "DIGITAL",
        "DROPBOX": "DIGITAL",
        "NEXTCLOUD": "DIGITAL",
        "OWN CLOUD": "DIGITAL",
        "CLOUD": "DIGITAL",
        "GOOGLE DRIVE": "DIGITAL",
        "GOOGLE": "DIGITAL",
        "GOOGLE CLOUD": "DIGITAL",
        "NEXTCLOUD": "DIGITAL",
    }

    ALIASES = {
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
        "ALMACENAMIENTO EN LA NUBE": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
        "NUBE": "SERVICIO DE ALMACENAMIENTO EN LA NUBE",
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
