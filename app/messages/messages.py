PERSON_NAME_DETECTION = "Posibles nombres de personas detectados. Valide la información y, si es falso positivo, haga caso omiso."
EMAIL_DETECTION = "Posibles correos electrónicos detectados. Valide la información y, si es falso positivo, haga caso omiso."
CURP_DETECTION = "Posibles CURP detectadas. Valide la información y, si es falso positivo, haga caso omiso."
RFC_DETECTION = "Posibles RFC detectados. Valide la información y, si es falso positivo, haga caso omiso."

MISSING_SUPPORT_TYPE = "Debe indicarse textualmente el tipo soporte acorde al tipo de mueble o espacio donde se resguarda la documentacion (Ejm. SOPORTE FÍSICO, SOPORTE DIGITAL o SOPORTE HÍBRIDO)."
MISSING_SUPPORT_TYPE_DIGITAL = "De acuerdo con el tipo de espacio donde almacena su documentacion ({support}), es necesario indicar: SOPORTE DIGITAL."
MISSING_SUPPORT_TYPE_FISICO = "De acuerdo con el tipo de espacio donde almacena su documentacion ({support}), es necesario indicar: SOPORTE FISICO."
MISSING_DOCUMENTATION_SIZE = "Debe especificarse el tamaño del expediente (en KB o MB para soporte digital, o la cantidad de fojas para soporte físico) porque el expediente se encuentra concluido."
MISSING_DOCUMENTATION_SIZE_DIGITAL = "Debe especificarse el tamaño del expediente digital en MB porque el expediente se encuentra concluido."
MISSING_DOCUMENTATION_SIZE_FISICO = "Debe especificarse la cantidad de fojas del expediente físico porque el expediente se encuentra concluido."

MISSING_LOCATION = "La ubicación está vacía. Registre el <strong>área productora</strong> y el <strong>tipo de mueble o espacio</strong> donde se resguarda la documentación."
MISSING_AREA = (
    "No se identificó el área productora. La ubicación debe indicar el "
    "<strong>área productora</strong> seguida del <strong>tipo de mueble</strong> "
    "(por ejemplo, archivero) o del <strong>tipo de espacio</strong> donde se "
    "encuentra la documentación."
)
MISSING_SUPPORTS = (
    "Falta indicar dónde se resguarda la documentación. Agregue el "
    "<strong>tipo de mueble</strong> (por ejemplo, archivero) o el "
    "<strong>tipo de espacio</strong> donde se encuentra."
)
COMPUTER_NAMES_DETECTION = (
    "Se detectaron posibles nombres de equipos de cómputo. "
    "Se sugiere evitar incluir esta información en la ubicación."
)

CLOUD_OR_PATHS_DETECTION = (
    "Se detectaron posibles rutas de acceso o servicios de almacenamiento. "
    "Se sugiere evitar incluir esta información en la ubicación."
)

INSTITUTIONAL_SYSTEMS_DETECTION = (
    "Se detectaron posibles nombres de sistemas institucionales. "
    "Se sugiere evitar incluir esta información en la ubicación."
)

PHYSICAL_LOCATION_REFERENCE_DETECTION = (
    "Se detectó una posible descripción que indica el lugar exacto "
    "donde se resguarda la documentación."
)

IDENTIFICATION_NUMBER_DETECTION = (
    "Se detectaron posibles números de inventario, serie o identificación. "
    "Se sugiere evitar incluir esta información en la ubicación."
)

#
INVALID_IG_FORMAT = (
    "El archivo no contiene ninguna hoja válida con formato del Inventario General. "
    "Verifique que el archivo cumpla con el formato requerido."
)

REQUIRED_VALUE_MISSING = 'No se encontró el valor para "{label}".'
INVALID_IG_FILE_TYPE = 'El valor para "Tipo de archivo" es inválido.'
