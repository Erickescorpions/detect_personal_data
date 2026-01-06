import re
import unicodedata
import spacy

nlp = spacy.load("es_core_news_sm")

# Normalizar (quitar acentos y pasar a mayúsculas)
def normalize(text: str) -> str:
    text = str(text)
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = text.upper().strip()
    # colapsar espacios múltiples
    text = re.sub(r'\s+', ' ', text)
    return text

# Heurísticas para decidir si es "ubicación específica"
def is_specific_location2(text: str) -> bool:
    s = normalize(text)

    # reglas rápidas
    # 1) si está vacío -> falso
    if not s:
        return False

    # 2) tokens y longitud
    tokens = s.split()
    n_tokens = len(tokens)
    n_chars = len(s)

    # 3) keywords que suelen indicar un nombre/etiqueta de ubicación
    location_keywords = [
        r'\bDEPARTAMENTO\b', r'\bAREA\b', r'\bOFICINA\b', r'\bLABORATORIO\b',
        r'\bUNIDAD\b', r'\bSALON\b', r'\bSALÓN\b', r'\bAULA\b', r'\bCENTRO\b',
        r'\bSEDE\b', r'\bSERVICIO\b', r'\bDIRECCION\b', r'\bCOORDINACION\b',
        r'\bEQUIPO\b', r'\bBODEGA\b', r'\bARCHIVO\b'
    ]
    kw_found = any(re.search(pat, s) for pat in location_keywords)

    # 4) indicadores que apuntan a texto descriptivo (no una etiqueta)
    descriptive_indicators = [
        'SOBRE', 'EN LA', 'EN EL', 'EN LOS', 'EN LAS', 'EN', 'NÚMERO', 'NUMERO',
        'RESGUARDO', 'SERIE', 'SE ENCUENTRA', 'LOCALIZADO', 'LOCALIZADA',
        'UBICADO', 'UBICADA', 'PERTENECE', 'ESTA', 'ESTÁ', 'CON', 'OBSERVACION',
        'SE ENCUENTRA', 'UBICACIÓN', 'UBICACION'
    ]
    has_description_word = any(ind in s for ind in descriptive_indicators)

    # 5) si tiene muchos signos de puntuación o oraciones (puntos) -> probablemente descriptivo
    sentence_like = ('.' in s) or (',' in s and n_tokens > 12)  # coma en una frase muy larga -> es oración

    # 6) heurística final:
    # - aceptar si contiene keyword y es relativamente corto (tokens <= 8 y chars <= 100),
    #   y no parece una descripción larga (no has_description_word o es corto)
    if kw_found and n_tokens <= 8 and n_chars <= 100 and not (has_description_word and n_chars > 40):
        return True

    # - aceptar si todo está en mayúsculas, pocos tokens, y contiene al menos una palabra tipo LUGAR
    if n_tokens <= 6 and n_chars <= 80 and kw_found:
        return True

    # - rechazar si detectamos claramente descripción larga
    if has_description_word and (n_chars > 40 or n_tokens > 12):
        return False

    # - fallback: si es muy corto y no contiene verbos o números de serie -> probable etiqueta
    if n_tokens <= 5 and not re.search(r'\b(NÚMERO|NUMERO|RESGUARDO|SERIE|#)\b', s):
        # pero requiere al menos una palabra "lugar-ish" (oficina/departamento/..)
        if kw_found or re.search(r'\b(DEP|DPT|OF)\b', s):
            return True

    return False

def is_specific_location(text: str) -> bool:
    '''
    True si el texto parece describir una ubicacion especifica (oficina, departamento, piso, aula, etc)\
    False si parece una descripcion general, indicando unicamente el departamente y donde se encuentra guardado.
    Ejemplos:
    - "DEPARTAMENTO DE VINCULACION, EQUIPO DE COMPUTO" -> False
    - "EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. \
       EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM." -> True
    - "
    '''
    
    # primero si o si debe venir el nombre del departamento o area
    s = normalize(text)
    # usamos NER de spacy para detectar entidades de tipo ORG (organización)
    doc = nlp(text)
    orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
    has_org = len(orgs) > 0
    print(f"ORG detectadas en {text}:", orgs)

    return True
    
    


# --- Pruebas con tus ejemplos ---
ej1 = "DEPARTAMENTO DE VINCULACION, EQUIPO DE COMPUTO"
ej2 = ("EN LA SECRETARIA GENERAL , AREA SECRETARIAL, SOBRE LA REPISA CON NÚMERO DE RESGUARDO 02425095. "
       "EL COMPLEMENTO ELECTRONICO SE ENCUENTRA LOCALIZADO EN LA MISMA UBICACIÓN, EN COMPUTADORA DELL SIN NÚMERO DE SERIE UNAM.")

print("Ejemplo 1 ->", is_specific_location(ej1))  # Esperado: True
print("Ejemplo 2 ->", is_specific_location(ej2))  # Esperado: False

# Pruebas extra rápidas
extras = [
    "OFICINA DE LA DIRECCIÓN, AULA 3",
    "Sala de juntas, piso 2",
    "Mesa sobre el archivo con ficha 12345",
    "BODEGA CENTRAL",
    "CENTRO DE DOCUMENTACIÓN PISO 7 ARCHIVERO" # Esperado: False
]
for x in extras:
    print(x, "->", is_specific_location(x))
