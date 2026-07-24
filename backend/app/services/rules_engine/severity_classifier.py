"""Maps a violation class name to a severity level. Isolated so severity
rules can be tuned without touching the rules engine's evaluation logic."""

from app.models.violation import ViolationSeverity

_SEVERITY_MAP: dict[str, ViolationSeverity] = {
    "Fall Detected": ViolationSeverity.HIGH,
    "No Hard Hat": ViolationSeverity.HIGH,
    "No Mask": ViolationSeverity.MEDIUM,
    "No Vest": ViolationSeverity.MEDIUM,
    "No Goggles": ViolationSeverity.MEDIUM,
    "No Gloves": ViolationSeverity.LOW,
}

_DEFAULT_SEVERITY = ViolationSeverity.MEDIUM


def classify_severity(violation_type: str) -> ViolationSeverity:
    return _SEVERITY_MAP.get(violation_type, _DEFAULT_SEVERITY)
