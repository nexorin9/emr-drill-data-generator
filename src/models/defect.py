from pydantic import BaseModel
from enum import Enum
from typing import Optional


class DefectType(str, Enum):
    MISSING_SIGNATURE = "missing_signature"
    MISSING_FIELD = "missing_field"
    DATE_INCONSISTENCY = "date_inconsistency"
    TIME_SEQUENCE_ERROR = "time_sequence_error"
    FORMAT_VIOLATION = "format_violation"
    MUTUAL_EXCLUSION_VIOLATION = "mutual_exclusion_violation"
    INCOMPLETE_CONTENT = "incomplete_content"
    DELAYED_RECORDING = "delayed_recording"
    ILLEGIBLE_CONTENT = "illegible_content"
    SIGNATURE_MISMATCH = "signature_mismatch"


class DefectSeverity(str, Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"


class Defect(BaseModel):
    defect_id: str
    section_id: str
    field_id: Optional[str] = None
    defect_type: DefectType
    severity: DefectSeverity
    description: str
    expected_fix: str
    rule_reference: Optional[str] = None