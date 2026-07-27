from dataclasses import dataclass
from app.infrastructure.excel.ig_header_validation_result import HeaderAnalyzerResult
from app.domain.models.ig.sheet_metadata import SheetMetadata


@dataclass
class SheetAnalysisResult:
    metadata: SheetMetadata
    headers: HeaderAnalyzerResult
