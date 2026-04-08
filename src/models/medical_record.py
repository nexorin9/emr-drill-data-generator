from pydantic import BaseModel
from typing import Dict, List, Optional
from enum import Enum
from datetime import datetime

from .patient import Patient
from .record_section import RecordSection
from .defect import Defect


class RecordStatus(str, Enum):
    DRAFT = "draft"
    COMPLETED = "completed"
    DEFECT_INJECTED = "defect_injected"
    VALIDATED = "validated"


class MedicalRecord(BaseModel):
    record_id: str
    patient: Patient
    sections: Dict[str, RecordSection] = {}
    status: RecordStatus = RecordStatus.DRAFT
    created_at: datetime
    updated_at: Optional[datetime] = None
    defects: List[Defect] = []
    drill_mode: bool = False

    def add_section(self, section: RecordSection):
        self.sections[section.section_id] = section

    def get_section(self, section_id: str) -> Optional[RecordSection]:
        return self.sections.get(section_id)

    def add_defect(self, defect: Defect):
        self.defects.append(defect)
        self.status = RecordStatus.DEFECT_INJECTED

    def get_defects_by_section(self, section_id: str) -> List[Defect]:
        return [d for d in self.defects if d.section_id == section_id]

    def to_dict(self) -> dict:
        return {
            "record_id": self.record_id,
            "patient": self.patient.model_dump(),
            "sections": {
                sid: {
                    "section_name": s.section_name,
                    "field_values": s.field_values,
                    "timestamp": s.timestamp.isoformat() if s.timestamp else None,
                    "completed": s.completed
                }
                for sid, s in self.sections.items()
            },
            "status": self.status.value,
            "defects": [d.model_dump() for d in self.defects],
            "drill_mode": self.drill_mode
        }