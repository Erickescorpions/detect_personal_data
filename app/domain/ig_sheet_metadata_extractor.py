from app.domain.models.ig.sheet_metadata import SheetMetadata
from app.shared.string_utils import normalize


class IGSheetMetadataExtractor:

    def __init__(self, format):
        self.format = format
        self.sheet = None

    def set_sheet(self, sheet):
        self.sheet = sheet

    def extract_metadata(self) -> SheetMetadata:
        if self.sheet is None:
            raise ValueError(
                "No se ha establecido ninguna hoja para extraer la metadata."
            )

        values = {}

        for row in self.sheet.iter_rows(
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

                        field = self.format.metadata_fields[label]

                        values[field] = normalize(str(next_cell.value))

                        break

        return SheetMetadata(
            fondo=values.get("fondo", ""),
            university_area=values.get("university_area", ""),
            university_area_code=values.get("university_area_code", ""),
            file_type=values.get("file_type", ""),
            producer_area=values.get("producer_area", ""),
            producer_key=values.get("producer_key", ""),
            delivery_date=values.get("delivery_date", ""),
        )
