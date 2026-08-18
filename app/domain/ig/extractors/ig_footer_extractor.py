from app.domain.ig.models.ig_footer import IGFooter
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.domain.models.validation_report import Observation
from app.shared.string_utils import normalize_lower
import re


class IGFooterExtractor:

    FOOTER_MARKERS = [
        "el presente inventario consta de",
        "paginas y ampara la cantidad de",
        "expedientes de los anos de",
        "contenidos en",
        "cajas, con un peso aproximado de",
        "kg",
        "y un tamano de",
        "mb.",
    ]

    YEAR_PATTERN = re.compile(r"\b\d{4}\b")

    def extract(self, sheet, footer_row):
        """
        Extrae los datos de cierre del inventario de la hoja.
        """

        if footer_row == -1:
            return IGFooter(
                observations=[
                    self._create_observation(
                        "No se encontraron los datos de cierre del inventario de la hoja.",
                        Severity.HIGH,
                    )
                ]
            )

        footer_cells = self._get_footer_cells(sheet, footer_row)

        if not self._validate_structure(footer_cells):
            return IGFooter(
                observations=[
                    self._create_observation(
                        "El formato del cierre del Inventario General no corresponde al establecido por el ACA. "
                        "Por favor, utilice el formato oficial disponible en "
                        "<a href='https://www.aca.unam.mx/instrumentos/formatos.php'>"
                        "https://www.aca.unam.mx/instrumentos/formatos.php"
                        "</a>.",
                        Severity.HIGH,
                    )
                ]
            )

        values = self._extract_values(footer_cells)

        observations = self._validate_values(values)

        return IGFooter(
            pages=values["pages"],
            expedientes=values["expedientes"],
            years=values["years"],
            boxes=values["boxes"],
            weight=values["weight"],
            size=values["size"],
            observations=observations,
        )

    def _get_footer_cells(self, sheet, footer_row):
        cells = []

        for row in sheet.iter_rows(
            min_row=footer_row,
            max_row=footer_row + 3,
            max_col=20,
        ):
            for cell in row:
                value = cell.value

                if isinstance(value, str):
                    value = value.strip()

                cells.append(value)

        # Solo eliminamos espacios/celdas vacías que sobren
        # al final del rango.
        while cells and cells[-1] in (None, ""):
            cells.pop()

        return cells

    def _validate_structure(self, footer_cells):
        if not footer_cells:
            return False

        marker_indexes = self._find_marker_indexes(footer_cells)

        if marker_indexes is None:
            return False

        return True

    def _find_marker_indexes(self, footer_cells):
        """
        Encuentra las posiciones de los textos estructurales
        del footer respetando su orden.
        """

        marker_indexes = {}
        current_index = 0

        for marker in self.FOOTER_MARKERS:
            index = self._find_marker(
                footer_cells,
                marker,
                start=current_index,
            )

            if index is None:
                return None

            marker_indexes[marker] = index
            current_index = index + 1

        return marker_indexes

    def _find_marker(self, cells, marker, start=0):
        marker = normalize_lower(marker)

        for index in range(start, len(cells)):
            value = cells[index]

            if value is None:
                continue

            normalized_value = normalize_lower(str(value))

            if normalized_value == marker:
                return index

        return None

    def _extract_values(self, footer_cells):
        return {
            "pages": self._extract_value_between(
                footer_cells,
                "el presente inventario consta de",
                "paginas y ampara la cantidad de",
            ),
            "expedientes": self._extract_value_between(
                footer_cells,
                "paginas y ampara la cantidad de",
                "expedientes de los anos de",
            ),
            "years": self._extract_value_between(
                footer_cells,
                "expedientes de los anos de",
                "contenidos en",
            ),
            "boxes": self._extract_value_between(
                footer_cells,
                "contenidos en",
                "cajas, con un peso aproximado de",
            ),
            "weight": self._extract_value_between(
                footer_cells,
                "cajas, con un peso aproximado de",
                "kg",
            ),
            "size": self._extract_value_between(
                footer_cells,
                "y un tamano de",
                "mb.",
            ),
        }

    def _extract_value_between(self, cells, start_marker, end_marker):
        start_index = self._find_marker(cells, start_marker)

        if start_index is None:
            return None

        end_index = self._find_marker(
            cells,
            end_marker,
            start=start_index + 1,
        )

        if end_index is None:
            return None

        values = [
            value
            for value in cells[start_index + 1 : end_index]
            if value not in (None, "")
        ]

        if not values:
            return None

        # Por ahora esperamos un solo valor entre cada marcador.
        return values[0]

    def _validate_values(self, values):
        observations = []

        if not self._validate_pages(values["pages"]):
            observations.append(
                self._create_observation(
                    "El número de páginas debe ser un número entero mayor que cero.",
                    Severity.MEDIUM,
                    values["pages"],
                )
            )

        if not self._validate_expedientes(values["expedientes"]):
            observations.append(
                self._create_observation(
                    "La cantidad de expedientes debe ser un número entero mayor que cero.",
                    Severity.MEDIUM,
                    values["expedientes"],
                )
            )

        if not self._validate_years(values["years"]):
            observations.append(
                self._create_observation(
                    'Los años reportados deben indicarse en el inventario. Ejemplo: "2024, 2025 y 2026".',
                    Severity.MEDIUM,
                    values["years"],
                )
            )

        if not self._validate_boxes(values["boxes"]):
            observations.append(
                self._create_observation(
                    'La cantidad de cajas debe ser un número entero mayor que cero o "X" cuando no corresponda.',
                    Severity.MEDIUM,
                    values["boxes"],
                )
            )

        if not self._validate_weight(values["weight"]):
            observations.append(
                self._create_observation(
                    'El peso debe ser un número mayor que cero o "X" cuando corresponda. Se permiten valores decimales.',
                    Severity.MEDIUM,
                    values["weight"],
                )
            )

        if not self._validate_size(values["size"]):
            observations.append(
                self._create_observation(
                    'El tamaño de los expedientes digitales debe ser un número mayor que cero o "X" cuando corresponda. Se permiten valores decimales.',
                    Severity.MEDIUM,
                    values["size"],
                )
            )

        return observations

    def _validate_pages(self, pages):
        return isinstance(pages, int) and not isinstance(pages, bool) and pages > 0

    def _validate_expedientes(self, expedientes):
        return (
            isinstance(expedientes, int)
            and not isinstance(expedientes, bool)
            and expedientes > 0
        )

    def _validate_years(self, years):
        if years is None:
            return False

        result = self.YEAR_PATTERN.search(str(years))

        return result is not None

    def _validate_boxes(self, boxes):
        return self._validate_number_or_x(boxes)

    def _validate_weight(self, weight):
        return self._validate_number_or_x(weight)

    def _validate_size(self, size):
        return self._validate_number_or_x(size)

    def _validate_number_or_x(self, value):
        if isinstance(value, str):
            return value.strip().lower() == "x"

        if isinstance(value, bool):
            return False

        if isinstance(value, (int, float)):
            return value > 0

        return False

    def _create_observation(self, message, severity, match=None):

        matches = [match] if match is not None else []

        return Observation(
            message=message, severity=severity, type=FindingType.FOOTER, matches=matches
        )
