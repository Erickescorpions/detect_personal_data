from dataclasses import dataclass, field
from typing import List, Dict
from app.domain.models.area_producer_catalog import AreaProducerCatalog


@dataclass
class SheetError:
    sheet_name: str
    message: str


@dataclass
class SheetData:
    name: str
    rows: List[List[str]]
    headers_map: Dict[str, int]
    data_row_start: int


@dataclass
class WorkbookData:
    sheet_names: List[str]
    university_area: str
    catalog_areas: AreaProducerCatalog
