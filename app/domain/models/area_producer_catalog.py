from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class AreaProducerCatalogItem:
    name: str = ""
    clave: str = ""
    sheet: str = ""


@dataclass
class AreaProducerCatalog:
    areas: List[AreaProducerCatalogItem] = field(default_factory=list)

    def get_area_names(self) -> List[str]:
        return [area.name for area in self.areas if area.name]

    def find_area(self, sheet: str) -> Optional[AreaProducerCatalogItem]:
        for area in self.areas:
            if area.sheet == sheet:
                return area

        return None
