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

                        if isinstance(value, str|int|float):
                            value = normalize(value)

                        field = self.format.metadata_fields[label]
                        values[field] = value

                        break

        errors = []

        if values.get("fondo") is None:
            errors.append('No se encontró el valor para "Fondo".')
        if values.get("university_area") is None:
            errors.append('No se encontró el valor para "Área universitaria".')
        if values.get("university_area_code") is None:
            errors.append('No se encontró el valor para "Clave de área universitaria".')
        if values.get("file_type") is None:
            errors.append('No se encontró el valor para "Tipo de archivo".')
        if values.get("producer_area") is None:
            errors.append('No se encontró el valor para "Área productora".')
        if values.get("producer_key") is None:
            errors.append('No se encontró el valor para "Clave de área productora".')
        if values.get("delivery_date") is None:
            errors.append('No se encontró el valor para "Fecha de entrega".')

        return SheetMetadata(
            errors=errors,
            fondo=values.get("fondo", ""),
            university_area=values.get("university_area", ""),
            university_area_code=values.get("university_area_code", ""),
            file_type=values.get("file_type", ""),
            producer_area=values.get("producer_area", ""),
            producer_key=values.get("producer_key", ""),
            delivery_date=values.get("delivery_date", ""),
        )
