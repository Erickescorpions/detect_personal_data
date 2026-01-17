import difflib

area = "SECRETARIA GENERAL"
location = "EN LA SECRETARIA GENERAL"
area = "SUBDIRECCION DE PROYECTOS EDUCATIVOS MEDIADOS POR TECNOLOGIAS"
location = "CUAED, EDIFICIO B, SEGUNDO PISO, ALA PONIENTE, CUBICULO DPV-02, EQUIPO DE COMPUTO NO. DE INVENTARIO 03004953"

diff = difflib.SequenceMatcher(None, area, location)
print("Similarity ratio:", diff.ratio())
print("Differences:")
for tag, i1, i2, j1, j2 in diff.get_opcodes():
    if tag != 'equal':
        print(f"{tag}: area[{i1}:{i2}] -> location[{j1}:{j2}] -> '{area[i1:i2]}' -> '{location[j1:j2]}'")