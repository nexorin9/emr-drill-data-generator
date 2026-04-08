import json
from pathlib import Path
from typing import Optional

from ..models.medical_record import MedicalRecord


class JSONExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, record: MedicalRecord, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = f"{record.record_id}.json"

        filepath = self.output_dir / filename

        data = {
            "record_id": record.record_id,
            "patient": {
                "patient_id": record.patient.patient_id,
                "name": record.patient.name,
                "gender": record.patient.gender,
                "age": record.patient.age,
                "admission_time": record.patient.admission_time.isoformat(),
                "discharge_time": record.patient.discharge_time.isoformat() if record.patient.discharge_time else None,
                "department": record.patient.department,
                "ward": record.patient.ward,
                "bed_number": record.patient.bed_number,
                "admitting_doctor": record.patient.admitting_doctor,
                "chief_complaint": record.patient.chief_complaint
            },
            "sections": {},
            "metadata": {
                "status": record.status.value,
                "created_at": record.created_at.isoformat(),
                "updated_at": record.updated_at.isoformat() if record.updated_at else None,
                "drill_mode": record.drill_mode,
                "defect_count": len(record.defects)
            },
            "defects": [],
            "validation_summary": self._generate_summary(record)
        }

        for section_id, section in record.sections.items():
            data["sections"][section_id] = {
                "section_name": section.section_name,
                "completed": section.completed,
                "timestamp": section.timestamp.isoformat() if section.timestamp else None,
                "field_values": section.field_values,
                "defect_ids": section.defects
            }

        for defect in record.defects:
            data["defects"].append({
                "defect_id": defect.defect_id,
                "section_id": defect.section_id,
                "field_id": defect.field_id,
                "defect_type": defect.defect_type.value,
                "severity": defect.severity.value,
                "description": defect.description,
                "expected_fix": defect.expected_fix,
                "rule_reference": defect.rule_reference
            })

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return str(filepath)

    def _generate_summary(self, record: MedicalRecord) -> dict:
        total_sections = len(record.sections)
        completed_sections = sum(1 for s in record.sections.values() if s.completed)

        defects_by_severity = {
            "critical": sum(1 for d in record.defects if d.severity.value == "critical"),
            "major": sum(1 for d in record.defects if d.severity.value == "major"),
            "minor": sum(1 for d in record.defects if d.severity.value == "minor")
        }

        return {
            "total_sections": total_sections,
            "completed_sections": completed_sections,
            "completion_rate": f"{completed_sections / total_sections * 100:.1f}%" if total_sections > 0 else "0%",
            "total_defects": len(record.defects),
            "defects_by_severity": defects_by_severity,
            "has_defects": len(record.defects) > 0
        }