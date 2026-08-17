from app.domain.models.validation_issue import ValidationIssue
from app.domain.models.validation_report import Observation
from app.domain.services.observations_review_service import observations_review
from app.domain.ig.models.ig_format import IGHeader

# --------------------------------------------------------------------------------------
# ---  REVISION DE OBSERVACIONES PARA DETECTAR INCONSISTENCIAS ENTRE LOS SOPORTES    ---
# ---                  REPORTADOS Y LOS DETECTADOS EN LA UBICACION                   ---
# --------------------------------------------------------------------------------------

# La revision de observaciones consiste:
# 1. Revisar que no cuente con ubicion especifica (que no tenga algun nombre de sistema institucional, numero de serie, descripcion de muebles, indicadores espaciales, etc). Si cuenta con ubicacion especifica, no se hace la revision de observaciones porque se asume que el responsable ya tiene toda la informacion necesaria para completar los datos del expediente. Si no cuenta con ubicacion especifica, se asume que el responsable no tiene toda la informacion y se le revisan las observaciones para detectar si hay alguna inconsistencia entre los soportes detectados en la ubicacion y lo que se indica en las observaciones (por ejemplo, si se detecta un soporte digital en la ubicacion pero en las observaciones no se indica el tamaño del expediente en KB o MB, es una inconsistencia y se le sugiere al responsable que indique el tamaño del expediente en las observaciones).
# 2. Revisar que se coloque los tipos de soporte en donde se resguardan los expedientes (SOPORTE FISICO, SOPORTE DIGITAL, SOPORTE HIBRIDO)
# y que esta informacion sea consistente entre la ubicacion y las observaciones
# 3. Revisar que si el expediente está cerrado (que tenga fecha de cierre), se indique el tamaño del expediente en las observaciones (en KB o MB para soporte digital, o la cantidad de fojas para soporte físico) y que esta informacion sea consistente con los soportes detectados en la ubicacion.


class ObservationValidator:

    def validate(self, context, supports):

        observations = []

        observations_value = context.get_text(IGHeader.OBSERVACIONES)
        date_end_value = context.get(IGHeader.CIERRE)
        row_idx = context.row_idx
        column_idx = context.get_col(IGHeader.OBSERVACIONES)

        detections = observations_review(observations_value, date_end_value, supports)

        for detection in detections:
            observations.append(
                Observation(
                    message=detection.message,
                    type=detection.type,
                    matches=detection.matches,
                    severity=detection.severity,
                    row=row_idx,
                    col=column_idx,
                    column_name=IGHeader.OBSERVACIONES.value,
                    register_number=context.get(IGHeader.REGISTRO),
                )
            )

        return observations
