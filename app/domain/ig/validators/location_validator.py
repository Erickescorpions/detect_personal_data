from app.domain.ig.models.row_context import RowContext
from app.domain.ig.models.ig_format import IGHeader
from app.domain.ig.parsing.parser import Parser
from app.domain.models.validation_report import Observation

# --------------------------------------------------------------------------------------
# ---  PARSEO DE UBICACION PARA OBTENER LOS SOPORTES Y LA OFICINA DONDE SE RESGUARDA ---
# --------------------------------------------------------------------------------------
# el parseo consiste en
# 1. Detectar el area donde se resguarda el expediente (si no se detecta, es una violacion)
# 2. Detectar los soportes reportados en la ubicacion (si no se detecta ninguno, es una violacion)
# 3. Detectar violaciones de formato (orden, uso de comas, etc)
# 4. Detectar fragmentos de texto que puedan indicar violaciones de contenido, se les considerara fragmentos
# si no se encuentra un soporte (como numeros de serie de muebles, nombres de sistemas institucionales, correos electronicos, indicadores espaciales, descripcion de muebles)

# --------------------------------------------------------------------
# ---  REVISION DE UBICACION PARA DETECTAR VIOLACIONES DE FORMATO  ---
# ---                 Y DE CONTENIDO (OFICINA Y SOPORTES)          ---
# --------------------------------------------------------------------

# se revisa:
# 1. Si no se detectó un área, es una violación
# 2. Si no se detectaron soportes, es una violación
# 3. Si se detectaron violaciones en el texto (como numeros de series de mueble, nombres de sistemas
# institucionales, correos electronicos, indicadores espaciales, descripcion de muebles) es una violación
# 4. Si existen fragmentos, es una violacion


class LocationValidator:

    def __init__(self, location_review):
        self.parser = Parser()
        self.location_review = location_review

    def validate(self, context: RowContext, area_names: list[str]):
        observations = []

        row_idx = context.row_idx
        column_idx = context.get_col(IGHeader.UBICACION)
        ubication_value = context.get_text(IGHeader.UBICACION)

        # obtiene area, soportes y tokens de la ubicacion
        parse_result = self.parser.parse(ubication_value, area_names)

        detections = []
        for token in parse_result.tokens:
            detections.extend(self.location_review.review(token))

        for detection in detections:

            observations.append(
                Observation(
                    message=detection.message,
                    type=detection.type,
                    matches=detection.matches,
                    severity=detection.severity,
                    row=row_idx,
                    col=column_idx,
                    column_name=IGHeader.UBICACION.value,
                    register_number=context.get(IGHeader.REGISTRO),
                )
            )

        for detection in parse_result.detections:
            observations.append(
                Observation(
                    message=detection.message,
                    type=detection.type,
                    matches=detection.matches,
                    severity=detection.severity,
                    row=row_idx,
                    col=column_idx,
                    column_name=IGHeader.UBICACION.value,
                    register_number=context.get(IGHeader.REGISTRO),
                )
            )

        observation_value = context.get_text(IGHeader.OBSERVACIONES)

        observation_col_detections = self.location_review.review(observation_value)

        for detection in observation_col_detections:
            observations.append(
                Observation(
                    message=detection.message,
                    type=detection.type,
                    matches=detection.matches,
                    severity=detection.severity,
                    row=row_idx,
                    col=context.get_col(IGHeader.OBSERVACIONES),
                    column_name=IGHeader.OBSERVACIONES.value,
                    register_number=context.get(IGHeader.REGISTRO),
                )
            )

        return observations, parse_result
