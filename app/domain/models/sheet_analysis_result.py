from dataclasses import dataclass
from app.domain.models.ig.ig_header_validation_result import HeaderAnalyzerResult
from app.domain.models.ig.sheet_metadata import SheetMetadata


@dataclass
class SheetAnalysisResult:
    metadata: SheetMetadata
    headers: HeaderAnalyzerResult
