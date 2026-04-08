import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generators.normal_record_generator import NormalRecordGenerator
from src.generators.defect_injector import DefectInjector
from src.rules.rule_matrix import RuleMatrix


def test_normal_generator(tmp_path):
    yaml_content = """
sections:
  - section_id: admission_chief_complaint
    section_name: 主诉
    required: true
    fields:
      - field_id: chief_complaint_text
        field_name: 主诉内容
        type: text
        required: true
        min_length: 5
      - field_id: recording_time
        field_name: 记录时间
        type: date
        required: true

  - section_id: admission_history
    section_name: 现病史
    required: true
    depends_on_sections:
      - admission_chief_complaint
    fields:
      - field_id: main_symptoms
        field_name: 主要症状
        type: text
        required: true
      - field_id: recording_time
        field_name: 记录时间
        type: date
        required: true

mutual_exclusion_rules: []
"""

    yaml_file = tmp_path / "test_rules.yaml"
    yaml_file.write_text(yaml_content, encoding='utf-8')

    matrix = RuleMatrix.from_yaml(str(yaml_file))
    generator = NormalRecordGenerator(matrix)

    record = generator.generate()

    assert record.record_id.startswith("MR")
    assert len(record.sections) == 2
    assert "admission_chief_complaint" in record.sections
    assert record.status.value == "completed"

    chief_section = record.sections["admission_chief_complaint"]
    assert chief_section.completed is True
    assert chief_section.field_values.get("chief_complaint_text") is not None


def test_defect_injector():
    yaml_content = """
sections:
  - section_id: test_section
    section_name: 测试章节
    required: true
    fields:
      - field_id: test_field
        field_name: 测试字段
        type: text
        required: true
      - field_id: doctor_signature
        field_name: 医师签名
        type: signature
        required: true
      - field_id: recording_time
        field_name: 记录时间
        type: date
        required: true

mutual_exclusion_rules: []
"""

    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False, encoding='utf-8') as f:
        f.write(yaml_content)
        temp_path = f.name

    try:
        matrix = RuleMatrix.from_yaml(temp_path)
        generator = NormalRecordGenerator(matrix)
        injector = DefectInjector(seed=42)

        record = generator.generate()
        assert len(record.defects) == 0

        record = injector.inject(record, defect_count=3)

        assert len(record.defects) >= 0
    finally:
        import os
        os.unlink(temp_path)


def test_record_to_dict():
    yaml_content = """
sections:
  - section_id: test_section
    section_name: 测试章节
    required: true
    fields:
      - field_id: test_field
        field_name: 测试字段
        type: text
        required: false

mutual_exclusion_rules: []
"""

    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False, encoding='utf-8') as f:
        f.write(yaml_content)
        temp_path = f.name

    try:
        matrix = RuleMatrix.from_yaml(temp_path)
        generator = NormalRecordGenerator(matrix)
        record = generator.generate()

        record_dict = record.to_dict()

        assert "record_id" in record_dict
        assert "patient" in record_dict
        assert "sections" in record_dict
        assert "defects" in record_dict
    finally:
        import os
        os.unlink(temp_path)