from datetime import datetime
from app.domain.models.ig.sheet_metadata import SheetMetadata
from app.shared.string_utils import normalize


class IGSheetMetadataExtractor:

    def __init__(self, format):
        self.format = format

    def extract_metadata(self, sheet) -> SheetMetadata:
        values = {}

        for row in sheet.iter_rows(
            min_row=1,
            max_row=self.format.metadata_scan_rows,
            min_col=1,
            max_col=self.format.metadata_scan_columns,
            values_only=False,
        ):

            for i, cell in enumerate(row):

                if cell.value is None:
                    continue

                label = normalize(str(cell.value))

                if label not in self.format.metadata_fields:
                    continue

                for next_cell in row[i + 1 :]:

                    if next_cell.value not in (None, ""):
                        value = next_cell.value
                        field = self.format.metadata_fields[label]
                        values[field] = value

                        break

        values = self._normalize_str_values(values)
        valid_values, errors = self._validate(values)

        return SheetMetadata(
            errors=errors,
            fondo=valid_values.get("fondo", ""),
            university_area=valid_values.get("university_area", ""),
            university_area_code=valid_values.get("university_area_code", 0),
            file_type=valid_values.get("file_type", ""),
            producer_area=valid_values.get("producer_area", ""),
            producer_key=valid_values.get("producer_key", 0),
            delivery_date=valid_values.get("delivery_date", ""),
        )

    def _validate(self, values: dict) -> list[str]:
        errors = []

        # reglas de validacion de los campos leidos
        # university area: str
        # university_area_code: int
        # file_type: str
        # producer_area: str
        # producer_key: float
        # delivery_date: datetime

        valid_values = values.copy()

        # fondo
        if values.get("fondo") is None:
            errors.append('No se encontró el valor para "Fondo".')
        elif not isinstance(values.get("fondo"), str):
            errors.append('El valor para "Fondo" debe ser una cadena de texto.')
            valid_values["fondo"] = ""

        # nombre del area universitaria
        if values.get("university_area") is None:
            errors.append('No se encontró el valor para "Área universitaria".')
        elif not isinstance(values.get("university_area"), str):
            errors.append(
                'El valor para "Área universitaria" debe ser una cadena de texto.'
            )
            valid_values["university_area"] = ""

        # codigo de area universitaria
        if values.get("university_area_code") is None:
            errors.append('No se encontró el valor para "Clave de área universitaria".')
        elif not isinstance(values.get("university_area_code"), int):
            errors.append(
                'El valor para "Clave de área universitaria" debe ser un número entero.'
            )
            valid_values["university_area_code"] = 0

        # tipo del archivo
        if values.get("file_type") is None:
            errors.append('No se encontró el valor para "Tipo de archivo".')
        elif not isinstance(values.get("file_type"), str) and values.get(
            "file_type"
        ) not in ("TRAMITE", "CONCENTRACION", "HISTORICO"):
            errors.append(
                'El valor para "Tipo de archivo" debe ser una cadena de texto.'
            )
            valid_values["file_type"] = ""

        # area productora
        if values.get("producer_area") is None:
            errors.append('No se encontró el valor para "Área productora".')
        elif not isinstance(values.get("producer_area"), str):
            errors.append(
                'El valor para "Área productora" debe ser una cadena de texto.'
            )
            valid_values["producer_area"] = ""

        # clave de area productora
        if values.get("producer_key") is None:
            errors.append('No se encontró el valor para "Clave de área productora".')
        elif not isinstance(values.get("producer_key"), (str, int, float)):
            errors.append(
                'El valor para "Clave de área productora" debe ser la correspondiente a la establecida en el organigrama, por ejemplo: "0", "0.1", "1.1.1", "4.3", etc.'
            )
            valid_values["producer_key"] = ""

        # fecha de entrega
        if values.get("delivery_date") is None:
            errors.append('No se encontró el valor para "Fecha de entrega".')
        elif not isinstance(values.get("delivery_date"), (datetime)):
            errors.append('El valor para "Fecha de entrega" debe ser una fecha.')
            valid_values["delivery_date"] = ""

        return valid_values, errors

    def _normalize_str_values(self, values: dict) -> dict:
        normalized_values = {}

        for key, value in values.items():
            if isinstance(value, str):
                normalized_values[key] = normalize(value)
            else:
                normalized_values[key] = value

        return normalized_values
