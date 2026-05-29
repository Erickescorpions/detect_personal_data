from dataclasses import dataclass


@dataclass
class DetectionPayload:
    type: str
    severity: str
    message: str
    matches: list[str] 