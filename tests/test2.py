import re
import unicodedata
import spacy

nlp = spacy.load("es_core_news_sm")

AREA_KEYWORDS = [
    "DEPARTAMENTO","AREA","ÁREA","FACULTAD","SECCION","SECCIÓN","UNIDAD",
    "COORDINACION","COORDINACIÓN","OFICINA","SUBDIRECCION","SUBDIRECCIÓN",
    "DIRECCION","DIRECCIÓN","SERVICIO","DIVISION","DIVISIÓN"
]
SOPORTE_KEYWORDS = [
    "EQUIPO","ARCHIVO","REPISA","BODEGA","ESTANTE","CAJA","EXPEDIENTE",
    "SALA","AULA","MESA","SERVIDOR","DISCO","PENDRIVE","USB","CD","DVD",
    "FOLDER","CARPETA","FICHA","ARMARIO","GAVETA"
]
DESCRIPTIVE_INDICATORS = [
    "SE ENCUENTRA","SE ENCUENTRA","SOBRE","NÚMERO","NUMERO","RESGUARDO","SERIE",
    "LOCALIZADO","LOCALIZADA","PERTENECE","ESTÁ","ESTA","ENCONTRADO"
]

def normalize(text):
    t = unicodedata.normalize("NFKD", str(text))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def contains_any(text, keywords):
    T = text.upper()
    return any(k.upper() in T for k in keywords)

def looks_descriptive(text):
    T = text.upper()
    if any(k in T for k in DESCRIPTIVE_INDICATORS):
        return True
    # oraciones completas / verbos frecuentes
    doc = nlp(text)
    verbs = [t for t in doc if t.pos_ == "VERB"]
    if len(verbs) >= 1 and len(text.split()) > 6:
        return True
    return False

def validate_location(text):
    """
    Devuelve (bool, motivo)
    True -> formato esperado: <area>, <soporte>
    False -> no cumple
    """
    if not text or not text.strip():
        return False, "Texto vacío"

    t = normalize(text)
    # dividir por coma (primera coma se interpreta como separador area/soporte)
    parts = [p.strip() for p in re.split(r',|;|-', t, maxsplit=1)]
    # si no hay separador, aún podemos intentar por salto de linea o por ' EN '
    if len(parts) == 1:
        # intentar split por ' EN ' cuando viene "Area EN Soporte" (menos común)
        if ' EN ' in t.upper():
            parts = [p.strip() for p in re.split(r'\bEN\b', t, maxsplit=1)]
        else:
            # sin separador --> si es corto y contiene palabra de area y soporte juntos (ej: "DEPARTAMENTO X EQUIPO Y")
            parts = [t]

    # si texto descriptivo -> no válido
    if looks_descriptive(t):
        return False, "Texto descriptivo (contiene verbos o indicadores de descripción)"

    # evaluar primera parte (area)
    first = parts[0] if parts else ""
    if not first:
        return False, "No se detectó área"

    # regla 1: si la primera parte contiene una keyword de area -> ok
    if contains_any(first, AREA_KEYWORDS):
        area_ok = True
    else:
        # alternativa: si la primera parte es corta (<=6 tokens) y nominal (sin verbos),
        # lo asumimos como posible area (ej. "VINCULACION")
        doc1 = nlp(first)
        tokens = [t for t in doc1 if not t.is_punct and not t.is_space]
        if len(tokens) <= 6 and not any(tok.pos_ == "VERB" for tok in tokens):
            area_ok = True
        else:
            area_ok = False

    # evaluar segunda parte (soporte) - si existe
    soporte_ok = False
    if len(parts) >= 2:
        second = parts[1]
        if contains_any(second, SOPORTE_KEYWORDS):
            soporte_ok = True
        else:
            # si segunda parte contiene palabra 'EQUIPO' aunque sea dentro de frase -> ok
            doc2 = nlp(second)
            if any(tok.lemma_.upper() in [k.upper() for k in SOPORTE_KEYWORDS] for tok in doc2):
                soporte_ok = True
            else:
                # si segunda parte corta y nominals sin verbos, puede ser soporte también
                tokens2 = [t for t in doc2 if not t.is_punct and not t.is_space]
                if len(tokens2) <= 6 and not any(tok.pos_ == "VERB" for tok in tokens2):
                    # pero preferimos que haya al menos una palabra sospechosa de soporte
                    soporte_ok = contains_any(second, ["EQUIPO","ARCHIVO","CAJA","BODEGA","ESTANTE","REPISA"])
    else:
        # sólo hubo una parte: si en esa parte aparece area y soporte en secuencia, buscar patrón "AREA ... EQUIPO"
        s_upper = t.upper()
        if contains_any(s_upper, AREA_KEYWORDS) and contains_any(s_upper, SOPORTE_KEYWORDS):
            soporte_ok = True

    # resultado final
    if area_ok and soporte_ok:
        return True, "Formato correcto: área + soporte detectados"
    if not area_ok:
        return False, "No se detectó un nombre de área válido en la primera parte"
    if not soporte_ok:
        return False, "No se detectó un soporte (equipo/archivo/repisa) en la segunda parte"

# pruebas
ej1 = "DEPARTAMENTO DE VINCULACION, EQUIPO DE COMPUTO"
ej2 = ("EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. "
       "EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM.")

print(validate_location(ej1))
print(validate_location(ej2))
