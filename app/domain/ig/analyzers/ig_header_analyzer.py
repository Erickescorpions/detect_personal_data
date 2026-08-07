from openpyxl.worksheet.worksheet import Worksheet
from app.domain.ig.models.ig_header_validation_result import HeaderAnalyzerResult
from app.domain.ig.models.ig_format import IGFormat
from app.domain.models.detection_result import DetectionResult
from app.domain.models.severity import Severity
from app.domain.models.validation_issue import ValidationIssue
from app.shared.string_utils import normalize


class IGHeaderAnalyzer:

    def __init__(self, format: IGFormat):
        self.format = format

    def validate(self, sheet: Worksheet) -> HeaderAnalyzerResult:
        header_row_index = self._find_header_row(sheet)

        if header_row_index == -1:
            return HeaderAnalyzerResult(
                headers_map={},
                data_row_start=0,
                errors=[
                    ValidationIssue(
                        category="formato",
                        message="",
                        detections=[
                            DetectionResult(
                                type="header",
                                message=f'No se encontró la fila de encabezados requerida en la hoja "{sheet.title}".',
                                matches=[sheet.title],
                                severity=Severity.HIGH,
                            )
                        ],
                    )
                ],
            )

        headers_map, errors = self._map_headers(sheet, header_row_index)

        data_row_start = header_row_index + 2

        return HeaderAnalyzerResult(
            errors=errors, headers_map=headers_map, data_row_start=data_row_start
        )

    """
        Encuentra la fila donde empiezan los encabezados requeridos.
    """

    def _find_header_row(self, sheet: Worksheet) -> int:

        first_required = normalize(self.format.required_headers[0])

        for index, row in enumerate(
            sheet.iter_rows(min_row=1, max_row=20, max_col=40, values_only=True),
            start=1,
        ):
            for cell in row:
                if normalize(cell) == first_required:
                    return index

        return -1

    def _map_headers(
        self,
        sheet: Worksheet,
        header_row_index: int,
    ) -> tuple[dict[str, int], list[str]]:

        row_main = [normalize(cell.value) for cell in sheet[header_row_index]]
        row_sub = [normalize(cell.value) for cell in sheet[header_row_index + 1]]

        headers_map = {}
        errors = []

        for required in self.format.required_headers:

            required_norm = normalize(required)
            found = False

            for col_idx, main_val in enumerate(row_main):

                sub_val = row_sub[col_idx] if col_idx < len(row_sub) else ""

                if required_norm in self.format.subheaders:
                    matches = sub_val == required_norm
                else:
                    matches = main_val == required_norm

                if matches:
                    headers_map[required_norm] = col_idx + 1
                    found = True
                    break

            if not found:
                errors.append(
                    ValidationIssue(
                        type="header",
                        matches=[required],
                        severity=Severity.HIGH,
                        message="",
                        detections=[
                            DetectionResult(
                                type="header",
                                message=f'El encabezado correspondiente a la columna "{required}" no se encontró.',
                                matches=[required],
                                severity=Severity.HIGH,
                            )
                        ],
                    )
                )

        return headers_map, errors
