import random
from datetime import datetime, timedelta
from typing import List, Optional

from ..models.medical_record import MedicalRecord, RecordStatus
from ..models.record_section import RecordSection
from ..models.defect import Defect, DefectType, DefectSeverity


class DefectInjector:
    DEFECT_TEMPLATES = {
        DefectType.MISSING_SIGNATURE: {
            'description': '缺少{field_name}签名',
            'severity': DefectSeverity.CRITICAL,
            'expected_fix': '请补充{field_name}签名',
            'probability': 0.15
        },
        DefectType.MISSING_FIELD: {
            'description': '{field_name}未填写',
            'severity': DefectSeverity.MAJOR,
            'expected_fix': '请填写{field_name}',
            'probability': 0.20
        },
        DefectType.DATE_INCONSISTENCY: {
            'description': '{field_name}日期与实际记录时间不一致',
            'severity': DefectSeverity.CRITICAL,
            'expected_fix': '请核对并更正{field_name}日期',
            'probability': 0.12
        },
        DefectType.TIME_SEQUENCE_ERROR: {
            'description': '{section_name}记录时间早于入院时间或逻辑顺序错误',
            'severity': DefectSeverity.CRITICAL,
            'expected_fix': '请核对{field_name}时间顺序',
            'probability': 0.10
        },
        DefectType.FORMAT_VIOLATION: {
            'description': '{field_name}格式不符合规范',
            'severity': DefectSeverity.MINOR,
            'expected_fix': '请按规范格式填写{field_name}',
            'probability': 0.15
        },
        DefectType.DELAYED_RECORDING: {
            'description': '{section_name}未在规定时间（入院{max_hours}小时内）完成',
            'severity': DefectSeverity.MAJOR,
            'expected_fix': '请及时完成{section_name}书写',
            'probability': 0.10
        },
        DefectType.INCOMPLETE_CONTENT: {
            'description': '{field_name}内容填写不完整',
            'severity': DefectSeverity.MAJOR,
            'expected_fix': '请补充完善{field_name}内容',
            'probability': 0.18
        }
    }

    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)

    def inject(
        self,
        record: MedicalRecord,
        defect_count: int = 5,
        defect_types: Optional[List[DefectType]] = None,
        severity_filter: Optional[List[DefectSeverity]] = None
    ) -> MedicalRecord:
        available_types = defect_types or list(self.DEFECT_TEMPLATES.keys())

        injected = 0
        attempts = 0
        max_attempts = defect_count * 10

        while injected < defect_count and attempts < max_attempts:
            attempts += 1

            section = random.choice(list(record.sections.values()))
            if not section.completed:
                continue

            defect_type = random.choice(available_types)

            if random.random() > self.DEFECT_TEMPLATES[defect_type]['probability']:
                continue

            defect = self._create_defect(record, section, defect_type, severity_filter)
            if defect:
                record.add_defect(defect)
                injected += 1

        if injected > 0:
            record.status = RecordStatus.DEFECT_INJECTED

        return record

    def _create_defect(
        self,
        record: MedicalRecord,
        section: RecordSection,
        defect_type: DefectType,
        severity_filter: Optional[List[DefectSeverity]]
    ) -> Optional[Defect]:
        template = self.DEFECT_TEMPLATES[defect_type]
        severity = template['severity']

        if severity_filter and severity not in severity_filter:
            return None

        field_rule = self._get_applicable_field(section, defect_type)
        if not field_rule:
            return None

        field_id = field_rule.get('field_id', 'unknown')
        field_name = field_rule.get('field_name', field_id)

        section_rule = record.sections.get(section.section_id)
        section_name = section_rule.section_name if section_rule else section.section_id

        description = template['description'].format(
            field_name=field_name,
            section_name=section_name,
            max_hours=48
        )
        expected_fix = template['expected_fix'].format(
            field_name=field_name,
            section_name=section_name
        )

        defect = Defect(
            defect_id=f"DEF{len(record.defects) + 1:04d}",
            section_id=section.section_id,
            field_id=field_id if defect_type not in [DefectType.TIME_SEQUENCE_ERROR, DefectType.DELAYED_RECORDING] else None,
            defect_type=defect_type,
            severity=severity,
            description=description,
            expected_fix=expected_fix,
            rule_reference=f"section:{section.section_id}"
        )

        self._apply_defect(record, section, defect)

        return defect


    def _get_applicable_field(self, section: RecordSection, defect_type: DefectType):
        from ..rules.field_rule import FieldRule, FieldType

        fields_metadata = {
            'chief_complaint_text': {'field_name': '主诉内容', 'type': FieldType.TEXT},
            'chief_complaint_duration': {'field_name': '症状持续时间', 'type': FieldType.TEXT},
            'admission_time': {'field_name': '入院时间', 'type': FieldType.DATE},
            'recording_time': {'field_name': '记录时间', 'type': FieldType.DATE},
            'onset_time': {'field_name': '发病时间', 'type': FieldType.DATE},
            'main_symptoms': {'field_name': '主要症状', 'type': FieldType.TEXT},
            'symptom_sequence': {'field_name': '症状演变', 'type': FieldType.TEXT},
            'treatment_history': {'field_name': '诊治经过', 'type': FieldType.TEXT},
            'primary_diagnosis': {'field_name': '主要诊断', 'type': FieldType.TEXT},
            'primary_diagnosis_code': {'field_name': '主要诊断编码', 'type': FieldType.TEXT},
            'secondary_diagnoses': {'field_name': '次要诊断', 'type': FieldType.MULTI_SELECT},
            'admitting_doctor': {'field_name': '入院医师签名', 'type': FieldType.SIGNATURE}
        }

        section_fields = list(section.field_values.keys())
        if not section_fields:
            return None

        field_id = random.choice(section_fields)

        if defect_type == DefectType.MISSING_SIGNATURE:
            sig_fields = [k for k in section_fields if 'signature' in k.lower() or 'doctor' in k.lower()]
            if sig_fields:
                field_id = random.choice(sig_fields)

        metadata = fields_metadata.get(field_id, {'field_name': field_id, 'type': FieldType.TEXT})
        metadata['field_id'] = field_id

        return metadata

    def _apply_defect(self, record: MedicalRecord, section: RecordSection, defect: Defect):
        if defect.defect_type == DefectType.MISSING_FIELD:
            if defect.field_id and defect.field_id in section.field_values:
                section.field_values[defect.field_id] = None

        elif defect.defect_type == DefectType.MISSING_SIGNATURE:
            if defect.field_id and defect.field_id in section.field_values:
                section.field_values[defect.field_id] = None

        elif defect.defect_type == DefectType.DATE_INCONSISTENCY:
            wrong_date = (datetime.now() - timedelta(days=random.randint(30, 365))).strftime('%Y-%m-%d %H:%M')
            if defect.field_id and defect.field_id in section.field_values:
                section.field_values[defect.field_id] = wrong_date

        elif defect.defect_type == DefectType.TIME_SEQUENCE_ERROR:
            admission_section = record.sections.get('admission_chief_complaint')
            if admission_section and admission_section.timestamp:
                wrong_time = admission_section.timestamp - timedelta(hours=random.randint(1, 24))
                section.timestamp = wrong_time
                if 'recording_time' in section.field_values:
                    section.field_values['recording_time'] = wrong_time.strftime('%Y-%m-%d %H:%M')

        elif defect.defect_type == DefectType.INCOMPLETE_CONTENT:
            if defect.field_id and defect.field_id in section.field_values:
                current = section.field_values[defect.field_id]
                if isinstance(current, str) and len(current) > 10:
                    section.field_values[defect.field_id] = current[:random.randint(3, 8)]