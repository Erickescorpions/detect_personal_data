from app.domain.models.detection_result import DetectionResult


class PersonalDataReviewService:

    def __init__(self, detector):
        self.detector = detector

    def review(self, text: str):
        detections = self.detector.detect_all(text)
        return detections
