from datetime import datetime
from app.domain.ig.models.sheet_metadata import SheetMetadata
from app.domain.models.detection_result import DetectionResult
from app.domain.models.severity import Severity
from app.domain.models.validation_issue import ValidationIssue
from app.domain.models.validation_report import Observation
from app.shared.string_utils import normalize
from copy import deepcopy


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
                        values[field] = {
                            "value": value,
                            "row": cell.row,
                            "column": next_cell.column,
                        }

                        break

        values = self._normalize_str_values(values)
        valid_values, observations = self._validate(values)

        return SheetMetadata(
            fondo=valid_values.get("fondo", {}).get("value", ""),
            university_area=valid_values.get("university_area", {}).get("value", ""),
            university_area_code=valid_values.get("university_area_code", {}).get(
                "value", 0
            ),
            file_type=valid_values.get("file_type", {}).get("value", ""),
            producer_area=valid_values.get("producer_area", {}).get("value", ""),
            producer_key=valid_values.get("producer_key", {}).get("value", 0),
            delivery_date=valid_values.get("delivery_date", {}).get("value", ""),
            observations=observations,
        )

    def _validate(self, values: dict):
        observations = []

        valid_values = deepcopy(values)

        def value(key):
            item = values.get(key)
            return item["value"] if item else None

        # Fondo
        if value("fondo") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Fondo".',
                    values.get("fondo"),
                    Severity.LOW,
                )
            )
        elif not isinstance(value("fondo"), str):
            observations.append(
                self._build_observation(
                    'El valor para "Fondo" debe ser una cadena de texto.',
                    values.get("fondo"),
                    Severity.LOW,
                )
            )
            valid_values["fondo"]["value"] = ""

        # Área universitaria
        if value("university_area") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Área universitaria".',
                    values.get("university_area"),
                    Severity.MEDIUM,
                )
            )
        elif not isinstance(value("university_area"), str):
            observations.append(
                self._build_observation(
                    'El valor para "Área universitaria" debe ser una cadena de texto.',
                    values.get("university_area"),
                    Severity.MEDIUM,
                )
            )
            valid_values["university_area"]["value"] = ""

        # Clave área universitaria
        if value("university_area_code") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Clave de área universitaria".',
                    values.get("university_area_code"),
                    Severity.MEDIUM,
                )
            )
        elif not isinstance(value("university_area_code"), int):
            observations.append(
                self._build_observation(
                    'El valor para "Clave de área universitaria" debe ser un número entero.',
                    values.get("university_area_code"),
                    Severity.MEDIUM,
                )
            )
            valid_values["university_area_code"]["value"] = 0

        # Tipo de archivo
        if value("file_type") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Tipo de archivo".',
                    values.get("file_type"),
                    Severity.LOW,
                )
            )
        elif not isinstance(value("file_type"), str) or value("file_type") not in (
            "TRAMITE",
            "CONCENTRACION",
            "HISTORICO",
        ):
            observations.append(
                self._build_observation(
                    'El valor para "Tipo de archivo" es inválido.',
                    values.get("file_type"),
                    Severity.LOW,
                )
            )
            valid_values["file_type"]["value"] = ""

        # Área productora
        if value("producer_area") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Área productora".',
                    values.get("producer_area"),
                    Severity.MEDIUM,
                )
            )
        elif not isinstance(value("producer_area"), str):
            observations.append(
                self._build_observation(
                    'El valor para "Área productora" debe ser una cadena de texto.',
                    values.get("producer_area"),
                    Severity.MEDIUM,
                )
            )
            valid_values["producer_area"]["value"] = ""

        # Clave área productora
        if value("producer_key") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Clave de área productora".',
                    values.get("producer_key"),
                    Severity.MEDIUM,
                )
            )
        elif not isinstance(value("producer_key"), (str, int, float)):
            observations.append(
                self._build_observation(
                    'El valor para "Clave de área productora" es inválido.',
                    values.get("producer_key"),
                    Severity.MEDIUM,
                )
            )
            valid_values["producer_key"]["value"] = ""

        # Fecha
        if value("delivery_date") is None:
            observations.append(
                self._build_observation(
                    'No se encontró el valor para "Fecha de entrega".',
                    values.get("delivery_date"),
                    Severity.MEDIUM,
                )
            )
        elif not isinstance(value("delivery_date"), datetime):
            observations.append(
                self._build_observation(
                    'El valor para "Fecha de entrega" debe ser una fecha.',
                    values.get("delivery_date"),
                    Severity.MEDIUM,
                )
            )
            valid_values["delivery_date"]["value"] = ""

        return valid_values, observations

    def _normalize_str_values(self, values: dict) -> dict:
        normalized_values = {}

        for key, item in values.items():
            if isinstance(item["value"], str):
                item["value"] = normalize(item["value"])

            normalized_values[key] = item

        return normalized_values

    def _field_value(self, values: dict, key: str):
        item = values.get(key)
        return item["value"] if item else None

    def _build_observation(self, message, value, severity) -> ValidationIssue:
        value = value or {}

        return Observation(
            message=message,
            type="metadata",
            matches=[str(value.get("value", ""))],
            severity=severity,
            row=value.get("row", 0),
            col=value.get("column", 0),
            register_number=None,
        )
