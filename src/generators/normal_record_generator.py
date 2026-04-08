import random
from datetime import datetime, timedelta
from typing import Optional

from faker import Faker

from ..models.patient import Patient
from ..models.medical_record import MedicalRecord, RecordStatus
from ..models.record_section import RecordSection
from ..rules.rule_matrix import RuleMatrix


fake = Faker('zh_CN')


class NormalRecordGenerator:
    def __init__(self, rule_matrix: RuleMatrix):
        self.rule_matrix = rule_matrix

    def generate(self, patient: Optional[Patient] = None) -> MedicalRecord:
        if patient is None:
            patient = Patient.generate_fake()

        record_id = f"MR{hex(random.getrandbits(48))[2:].upper().zfill(12)}"
        record = MedicalRecord(
            record_id=record_id,
            patient=patient,
            status=RecordStatus.DRAFT,
            created_at=datetime.now(),
            drill_mode=False
        )

        base_time = patient.admission_time

        for section_id in self.rule_matrix.sections_order:
            section = self._generate_section(section_id, patient, base_time)
            record.add_section(section)

        record.status = RecordStatus.COMPLETED
        return record

    def _generate_section(self, section_id: str, patient: Patient, base_time: datetime) -> RecordSection:
        section_rule = self.rule_matrix.section_rules.get(section_id)
        if not section_rule:
            raise ValueError(f"Unknown section: {section_id}")

        section = RecordSection(
            section_id=section_id,
            section_name=section_rule.section_name
        )

        for field_rule in self.rule_matrix.get_section_fields(section_id):
            value = self._generate_field_value(field_rule, patient, base_time)
            section.set_value(field_rule.field_id, value)

        recording_time = self._calculate_recording_time(section_id, base_time, section_rule)
        section.mark_completed(recording_time)

        return section

    def _generate_field_value(self, field_rule, patient: Patient, base_time: datetime):
        from ..rules.field_rule import FieldType

        if field_rule.field_type == FieldType.SIGNATURE:
            return patient.admitting_doctor

        if field_rule.field_type == FieldType.TEXT:
            return self._generate_text_content(field_rule, patient)

        if field_rule.field_type == FieldType.DATE:
            return self._generate_date(field_rule, patient, base_time)

        if field_rule.field_type == FieldType.NUMBER:
            return str(random.randint(1, 200))

        if field_rule.field_type == FieldType.SELECT and field_rule.options:
            return random.choice(field_rule.options)

        if field_rule.field_type == FieldType.MULTI_SELECT and field_rule.options:
            count = random.randint(0, min(3, len(field_rule.options)))
            return random.sample(field_rule.options, count)

        return ""

    def _generate_text_content(self, field_rule, patient: Patient) -> str:
        if 'chief_complaint' in field_rule.field_id:
            complaints = [
                f"{patient.chief_complaint}",
                f"反复{patient.chief_complaint}2周，加重3天",
                f"{patient.chief_complaint}1月余，再发3天"
            ]
            return random.choice(complaints)

        if 'symptom' in field_rule.field_id.lower() or 'onset' in field_rule.field_id.lower():
            return fake.text(max_nb_chars=min(field_rule.max_length or 200, 200))

        return fake.text(max_nb_chars=min(field_rule.max_length or 100, 100))

    def _generate_date(self, field_rule, patient: Patient, base_time: datetime) -> str:
        if 'admission' in field_rule.field_id.lower():
            return base_time.strftime('%Y-%m-%d %H:%M')

        offset_hours = random.randint(1, 48)
        recorded_time = base_time + timedelta(hours=offset_hours)
        return recorded_time.strftime('%Y-%m-%d %H:%M')

    def _calculate_recording_time(self, section_id: str, base_time: datetime, section_rule) -> datetime:
        if section_rule.max_age_hours:
            max_offset = section_rule.max_age_hours
        else:
            max_offset = 48

        offset = random.randint(1, max(1, max_offset // 2))
        return base_time + timedelta(hours=offset)