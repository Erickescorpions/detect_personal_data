from dataclasses import dataclass
from typing import Dict
from app.domain.ig.models.ig_excel_structure import WorkbookData
from app.domain.ig.models.sheet_analysis_result import SheetAnalysisResult


@dataclass
class WorkbookAnalysisResult:
    sheets_analysis: Dict[str, SheetAnalysisResult]
    data: WorkbookData
