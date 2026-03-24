from dataclasses import dataclass, field
from typing import List, Dict
from app.domain.ig_area_catalog_extractor import AreaCatalog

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
    catalog_areas: AreaCatalog
