from copy import deepcopy
from datetime import date, datetime

from app.domain.ig.models.sheet_metadata import SheetMetadata
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.domain.models.validation_report import Observation
from app.messages import messages
from app.shared.string_utils import normalize


class IGSheetMetadataExtractor:

    VALID_FILE_TYPES = {
        "TRAMITE",
        "CONCENTRACION",
        "HISTORICO",
    }

    STRING_FIELDS = {
        "fondo",
        "university_area",
        "university_area_code",
        "file_type",
        "producer_area",
        "producer_key",
    }

    def __init__(self, format):
        self.format = format

    def extract_metadata(self, sheet) -> SheetMetadata:
        raw_values = self._extract_values(sheet)
        normalized_values = self._normalize_values(raw_values)
        values, observations = self._validate(normalized_values)

        return SheetMetadata(
            fondo=self._get_value(values, "fondo", ""),
            university_area=self._get_value(
                values,
                "university_area",
                "",
            ),
            university_area_code=self._get_value(
                values,
                "university_area_code",
                "",
            ),
            file_type=self._get_value(
                values,
                "file_type",
                "",
            ),
            producer_area=self._get_value(
                values,
                "producer_area",
                "",
            ),
            producer_key=self._get_value(
                values,
                "producer_key",
                "",
            ),
            delivery_date=self._get_value(
                values,
                "delivery_date",
                None,
            ),
            observations=observations,
        )

    def _extract_values(self, sheet) -> dict:
        values = {}

        for row in sheet.iter_rows(
            min_row=1,
            max_row=self.format.metadata_scan_rows,
            min_col=1,
            max_col=self.format.metadata_scan_columns,
            values_only=False,
        ):
            for index, cell in enumerate(row):

                if cell.value in (None, ""):
                    continue

                label = normalize(str(cell.value))

                if label not in self.format.metadata_fields:
                    continue

                field = self.format.metadata_fields[label]

                value_cell = self._find_value_cell(row, index)

                if value_cell is None:
                    continue

                values[field] = {
                    "value": value_cell.value,
                    "row": cell.row,
                    "column": value_cell.column,
                }

        return values

    @staticmethod
    def _find_value_cell(row, index):
        for cell in row[index + 1 :]:
            if cell.value not in (None, ""):
                return cell

        return None

    def _normalize_values(self, values: dict) -> dict:
        normalized = deepcopy(values)

        for field, item in normalized.items():

            if field in self.STRING_FIELDS:
                item["value"] = self._normalize_string(item.get("value"))

            elif field == "delivery_date":
                item["value"] = self._normalize_date(item.get("value"))

        return normalized

    @staticmethod
    def _normalize_string(value) -> str:
        if value is None:
            return ""

        return normalize(str(value))

    @staticmethod
    def _normalize_date(value) -> datetime | None:

        if value is None:
            return None

        if isinstance(value, datetime):
            return value

        if isinstance(value, date):
            return datetime.combine(value, datetime.min.time())

        if isinstance(value, str):

            value = value.strip()

            if not value:
                return None

            formats = (
                "%Y-%m-%d",
                "%d/%m/%Y",
                "%d-%m-%Y",
                "%Y-%m-%d %H:%M:%S",
            )

            for date_format in formats:
                try:
                    return datetime.strptime(value, date_format)
                except ValueError:
                    continue

        return None

    def _validate(self, values: dict):
        observations = []
        valid_values = deepcopy(values)

        self._validate_required_string(
            values,
            valid_values,
            observations,
            key="fondo",
            label="Fondo",
            severity=Severity.LOW,
        )

        self._validate_required_string(
            values,
            valid_values,
            observations,
            key="university_area",
            label="Área universitaria",
            severity=Severity.MEDIUM,
        )

        self._validate_required_string(
            values,
            valid_values,
            observations,
            key="university_area_code",
            label="Clave de área universitaria",
            severity=Severity.MEDIUM,
        )

        self._validate_file_type(
            values,
            valid_values,
            observations,
        )

        self._validate_required_string(
            values,
            valid_values,
            observations,
            key="producer_area",
            label="Área productora",
            severity=Severity.MEDIUM,
        )

        self._validate_required_string(
            values,
            valid_values,
            observations,
            key="producer_key",
            label="Clave de área productora",
            severity=Severity.MEDIUM,
        )

        self._validate_delivery_date(
            values,
            valid_values,
            observations,
        )

        return valid_values, observations

    def _validate_required_string(
        self,
        values,
        valid_values,
        observations,
        *,
        key,
        label,
        severity,
    ):
        value = self._get_value(values, key)

        if not value:
            observations.append(
                self._build_observation(
                    messages.REQUIRED_VALUE_MISSING.format(label=label),
                    values.get(key),
                    severity,
                )
            )

            self._set_value(valid_values, key, "")

    def _validate_file_type(
        self,
        values,
        valid_values,
        observations,
    ):
        value = self._get_value(values, "file_type")

        if not value:
            observations.append(
                self._build_observation(
                    messages.REQUIRED_VALUE_MISSING.format(label="Tipo de archivo"),
                    values.get("file_type"),
                    Severity.LOW,
                )
            )

            self._set_value(valid_values, "file_type", "")

            return

        if value not in self.VALID_FILE_TYPES:
            observations.append(
                self._build_observation(
                    messages.INVALID_IG_FILE_TYPE,
                    values.get("file_type"),
                    Severity.LOW,
                )
            )

            self._set_value(valid_values, "file_type", "")

    def _validate_delivery_date(
        self,
        values,
        valid_values,
        observations,
    ):
        value = self._get_value(values, "delivery_date")

        if value is None:
            observations.append(
                self._build_observation(
                    messages.REQUIRED_VALUE_MISSING.format(label="Fecha de entrega"),
                    values.get("delivery_date"),
                    Severity.MEDIUM,
                )
            )

            self._set_value(valid_values, "delivery_date", None)

    @staticmethod
    def _get_value(values, key, default=None):
        item = values.get(key)

        if item is None:
            return default

        return item.get("value", default)

    @staticmethod
    def _set_value(values, key, value):
        if key in values:
            values[key]["value"] = value

    @staticmethod
    def _build_observation(
        message,
        field,
        severity,
    ) -> Observation:

        field = field or {}
        value = field.get("value", "")
        matches = [str(value)] if value else []

        return Observation(
            message=message,
            type=FindingType.IDENTIFICACION_IG,
            matches=matches,
            severity=severity,
            row=field.get("row", 0),
            col=field.get("column", 0),
            register_number=None,
        )
