from dataclasses import dataclass
from app.domain.ig.models.ig_header_validation_result import HeaderAnalyzerResult
from app.domain.ig.models.sheet_metadata import SheetMetadata


@dataclass
class SheetAnalysisResult:
    metadata: SheetMetadata
    headers: HeaderAnalyzerResult
