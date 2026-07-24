"""
ComplianceRulesEngine — the single source of truth for "what counts as a
violation". This is deliberately isolated from both the DetectionSource and
the API layer: raw detections come in, violation candidates go out. Neither
the frontend nor the AI model should ever encode this logic themselves.
"""

from app.models.detection import DetectionFrame
from app.models.violation import ViolationSeverity
from app.services.rules_engine.severity_classifier import classify_severity

# Detection classes that directly represent a PPE violation.
_VIOLATION_CLASSES = {
    "No Hard Hat",
    "No Vest",
    "No Gloves",
    "No Mask",
    "No Goggles",
    "Fall Detected",
}


class ComplianceRulesEngine:
    def __init__(self, confidence_threshold: float = 0.75):
        self._confidence_threshold = confidence_threshold

    def evaluate(self, frame: DetectionFrame) -> list[dict]:
        """
        Inspect a detection frame and return a list of violation candidates
        (plain dicts, ready to be handed to ViolationCreate + persisted).
        Returns an empty list if the frame is fully compliant.
        """
        violations: list[dict] = []
        detected_classes = [d.class_name for d in frame.detections]

        for detection in frame.detections:
            if detection.class_name not in _VIOLATION_CLASSES:
                continue
            if detection.confidence < self._confidence_threshold:
                continue

            violations.append(
                {
                    "camera_id": frame.camera_id,
                    "timestamp": frame.timestamp,
                    "violation_type": detection.class_name,
                    "detected_classes": detected_classes,
                    "confidence": detection.confidence,
                    "severity": classify_severity(detection.class_name),
                    "bounding_boxes": [detection.bounding_box] if detection.bounding_box else [],
                }
            )

        return violations
