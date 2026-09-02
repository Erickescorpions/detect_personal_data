from app.domain.models.codigo_clasificacion import CodigoClasificacion


class CodigoClasificacionParser:
    def parse(self, codigo_clasificacion):
        # el codigo de clasificacion tiene la sig estructura:
        # UNAM:1S.19.1/551-0"2026"/1
        # UNAM -> Fondo
        # 1S.19.1 -> Serie
        # 551-0 -> Area universitaria - Area productora
        # 2026 -> Año de apertura
        # 1 -> Numero de expediente (secuencia)

        parts = codigo_clasificacion.split("/")
        # ['UNAM:1S.19.1', '551-0"2026"', '1']
        if len(parts) != 3:
            raise ValueError(
                "El código de clasificación debe contener tres partes "
                "separadas por '/': fondo y serie, área y año de apertura, y secuencia."
            )

        # parts[0] -> 'UNAM:1S.19.1'
        fondo_y_serie = parts[0].split(":")

        # ['UNAM', '1S.19.1']
        if len(fondo_y_serie) != 2:
            raise ValueError(
                "El código de clasificación debe contener el fondo y la serie "
                "separados por ':'."
            )

        [fondo, serie] = fondo_y_serie
        # parts[1] -> '551-0"2026"'
        area_y_anio = parts[1].replace("“", '"').replace("”", '"').split('"')

        # ['551-0', '2026', '']
        if len(area_y_anio) != 3:
            raise ValueError(
                "El código de clasificación no tiene el formato esperado. "
                'El año de apertura debe estar delimitado por comillas dobles (").'
            )

        [conjunto_area, anio_apertura, _] = area_y_anio

        area_universitaria_y_productora = conjunto_area.split("-")
        # ['551', '0']
        if len(area_universitaria_y_productora) != 2:
            raise ValueError(
                "El área universitaria y el área productora deben estar "
                "separadas por '-'."
            )

        [area_universitaria, area_productora] = area_universitaria_y_productora

        secuencia = parts[2] if parts[2] else None

        return CodigoClasificacion(
            fondo=fondo,
            serie=serie,
            area_universitaria=area_universitaria,
            area_productora=area_productora,
            anio_apertura=anio_apertura,
            secuencia=secuencia,
        )
