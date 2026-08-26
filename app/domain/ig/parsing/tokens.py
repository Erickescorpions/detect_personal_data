SEPARATORS = [",", ".", "-", "_"]
SPECIAL_CHARACTERS = [",", "/", "\\", ".", ";", "-"]

# MARCAS / EQUIPOS
PC_BRANDS = [
    "DELL",
    "HP",
    "HEWLETT PACKARD",
    "LENOVO",
    "ACER",
    "ASUS",
    "TOSHIBA",
    "APPLE",
    "SAMSUNG",
    "MSI",
    "IBM",
    "COMPAQ",
    "HUAWEI",
    "SONY",
    "FUJITSU",
    "PANASONIC",
    "LG",
    "GATEWAY",
    "ALIENWARE",
    "RAZER",
    "VAIO",
    "MICROSOFT",
    "EPSON",
    "XEROX",
    "CANON",
    "BROTHER",
    "KYOCERA",
    "INTEL",
    "AMD",
    "NVIDIA",
    "CISCO",
    "UBIQUITI",
    "TP-LINK",
    "NETGEAR",
    "ASROCK",
    "ZEBRA",
    "LEXMARK",
]

# SERVICIOS EN LA NUBE
CLOUD_KEYWORDS = [
    "DRIVE",
    "GOOGLE DRIVE",
    "ONEDRIVE",
    "DROPBOX",
    "OWN CLOUD",
    "NEXTCLOUD",
    "GOOGLE CLOUD",
    "ICLOUD",
    # "MEGA",
    "SHAREPOINT",
    "AZURE",
    "AWS",
    "S3",
]


# PATRONES DE RUTAS
PATH_PATTERNS = [
    r"[A-Z]:\\[^\s]*",
    r"https?://[^\s]+",
    r"www\.[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    r"\\\\[A-Za-z0-9._-]+\\[^\s]*",  # rutas de red \\servidor\carpeta
]

# MOBILIARIO
FURNITURE = [
    "ANAQUEL",
    "ARCHIVERO",
    "ARMARIO",
    "CAJA",
    "CAJON",
    "CAJONERA",
    "CREDENZA",
    "CUBICULO",
    "ESCRITORIO",
    "ESTANTE",
    "GAVETA",
    "LIBRERO",
    "LOCKER",
    "REPISA",
    "MUEBLE",
    "REVISTERO",
    "MESA",
    "GABINETE",
    "ESTANTERIA",
    "ENTREPANO",
    "ARCHIVADOR",
    "RACK",
    "GAVETERO",
    "VITRINA",
]

# DESCRIPTORES
FURNITURE_DESCRIPTORS = [
    # materiales
    "METALICO",
    "MADERA",
    "PLASTICO",
    "ALUMINIO",
    "ACRILICO",
    "VIDRIO",
    # colores
    "GRIS",
    "NEGRO",
    "BLANCO",
    "ROJO",
    "AZUL",
    "VERDE",
    "AMARILLO",
    "ANARANJADO",
    "CAFE",
    "COLORIDO",
    "CLARO",
    "OSCURO",
    "BEIGE",
    "PLATEADO",
    # tamaños/pesos
    "PESADO",
    "GRANDE",
    "MEDIANO",
    "CHICO",
    "PEQUEÑO",
    "LIGERO",
    "ALTO",
    "BAJO",
    "ANGOSTO",
    "ANCHO",
    # posiciones
    "IZQUIERDO",
    "DERECHO",
    "SUPERIOR",
    "INFERIOR",
    "CENTRAL",
]

SPACIAL_INDICATORS = [
    "DENTRO",
    "FUERA",
    "ARRIBA",
    "ABAJO",
    "SOBRE",
    "BAJO",
    "AL LADO",
    "CERCANO",
    "LEJOS",
    "DELANTE",
    "DETRAS",
    "ENTRE",
    "FRENTE",
    "JUNTO",
    "CERCA",
]

# UBICACIONES ESPACIALES
LOCATION_UNITS = [
    "SALA",
    "CUARTO",
    "BODEGA",
    "PISO",
    "PLANTA",
    "EDIFICIO",
    "ALA",
    "NIVEL",
    "PASILLO",
    "RECEPCION",
    "SITE",
    "SOTANO",
    "AZOTEA",
    "TORRE",
    "MODULO",
    "VENTANILLA",
]

# SISTEMAS INSTITUCIONALES
INSTITUTIONAL_SYSTEMS = [
    "SICOP",
    "SISTEMA INTEGRAL DE CONTROL PATRIMONIAL",
    "SIC",
    "SISTEMA INSTITUCIONAL DE COMPRAS",
]

# CONTROL DE INVENTARIO COMO NO SERIE
INVENTORY_KEYWORDS = [
    "NO INVENTARIO",
    "NUM INVENTARIO",
    "NUMERO DE INVENTARIO",
    "SERIE",
    "NO SERIE",
    "ACTIVO FIJO",
    "NO INVENTARIO",
    "NUM INVENTARIO",
    "N° INVENTARIO",
    "FOLIO",
    "CODIGO",
    "CÓDIGO",
    "IDENTIFICADOR",
    "ETIQUETA",
    "ID",
    "PATRIMONIO",
    "NUMERO DE SERIE",
    "NO SERIE",
    "SN",
    "S N",
    "INVENTARIO",
]


class SupportCatalog:
    CANONICAL = {
        "ANAQUEL": "FISICO",
        "ARCHIVERO": "FISICO",
        "ARMARIO": "FISICO",
        "CAJA": "FISICO",
        "CAJON": "FISICO",
        "CAJONERA": "FISICO",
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
        "ESTANTERIA": "FISICO",
        "ENTREPANO": "FISICO",
        "ARCHIVADOR": "FISICO",
        "RACK": "FISICO",
        "GAVETERO": "FISICO",
        "VITRINA": "FISICO",
        "COMPUTADORA": "DIGITAL",
        "EQUIPO DE COMPUTO": "DIGITAL",
        "LAPTOP": "DIGITAL",
        "DISCO DURO": "DIGITAL",
        "DISCO SOLIDO": "DIGITAL",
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
        "PLATAFORMA DE ALOJAMIENTO": "DIGITAL",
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
