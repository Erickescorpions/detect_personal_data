
SEPARATORS = [',', '/', '\\']
VALID_SUPPORTS_KEYWORDS = [
    "ARCHIVERO",
    "ANAQUEL",
    "REPISA",
    "LIBRERO",
    "CREDENZA",

    "ESCRITORIO",
    "EQUIPO DE COMPUTO",
    "COMPUTADORA",
    "LAPTOP",
    "SERVIDOR",
    "DISCO DURO",
    "SISTEMA",
    "CORREO ELECTRÓNICO",
    "PÁGINA WEB",
    "SERVICIO DE ALMACENAMIENTO EN LA NUBE"
]



class SupportType:

    supports = {
        "ARCHIVERO": "FISICA",
        "ANAQUEL": "FISICA",
        "REPISA": "FISICA",
        "LIBRERO": "FISICA",
        "CREDENZA": "FISICA",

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
