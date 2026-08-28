from enum import Enum


class Severity(str, Enum):

    LOW = "BAJA"
    MEDIUM = "MEDIA"
    HIGH = "ALTA"
