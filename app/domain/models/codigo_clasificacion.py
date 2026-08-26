from dataclasses import dataclass


@dataclass
class CodigoClasificacion:
    fondo: str
    serie: str
    area_universitaria: str
    area_productora: str
    anio_apertura: str
    secuencia: str | None = None

    def __str__(self):
        return f'{self.fondo}:{self.serie}/{self.area_universitaria}-{self.area_productora}"{self.anio_apertura}"/{self.secuencia}'

    # def key(self):
    #     return f"{self.serie}-{self.anio_apertura}"
