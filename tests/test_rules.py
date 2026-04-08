import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rules.rule_matrix import RuleMatrix
from src.rules.field_rule import FieldRule, FieldType
from src.rules.mutual_exclusion_rule import MutualExclusionRule


def test_field_rule_required():
    rule = FieldRule(
        section_id="test",
        field_id="test_field",
        field_name="测试字段",
        field_type=FieldType.TEXT,
        required=True,
        min_length=5
    )

    valid, msg = rule.validate_value("Hello World")
    assert valid is True
    assert msg is None

    valid, msg = rule.validate_value("")
    assert valid is False
    assert "必填项" in msg

    valid, msg = rule.validate_value("Hi")
    assert valid is False
    assert "长度不足" in msg


def test_field_rule_options():
    rule = FieldRule(
        section_id="test",
        field_id="diagnosis",
        field_name="诊断",
        field_type=FieldType.SELECT,
        required=True,
        options=["高血压", "糖尿病", "冠心病"]
    )

    valid, msg = rule.validate_value("高血压")
    assert valid is True

    valid, msg = rule.validate_value("艾滋病")
    assert valid is False
    assert "允许范围" in msg


def test_mutual_exclusion_rule():
    rule = MutualExclusionRule(
        rule_id="me_test",
        rule_name="测试互斥",
        exclusive_groups=[["field_a", "field_b"]]
    )

    valid, errors = rule.validate({"field_a": "value_a", "field_b": ""})
    assert valid is True

    valid, errors = rule.validate({"field_a": "value_a", "field_b": "value_b"})
    assert valid is False
    assert len(errors) > 0


def test_rule_matrix_from_yaml(tmp_path):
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
        min_length: 3

mutual_exclusion_rules: []
"""

    yaml_file = tmp_path / "test_rules.yaml"
    yaml_file.write_text(yaml_content, encoding='utf-8')

    matrix = RuleMatrix.from_yaml(str(yaml_file))

    assert "test_section" in matrix.section_rules
    assert len(matrix.get_section_fields("test_section")) == 1
    assert matrix.get_section_fields("test_section")[0].required is True


def test_rule_matrix_validate_section(tmp_path):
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

mutual_exclusion_rules: []
"""

    yaml_file = tmp_path / "test_rules.yaml"
    yaml_file.write_text(yaml_content, encoding='utf-8')

    matrix = RuleMatrix.from_yaml(str(yaml_file))

    valid, errors = matrix.validate_section("admission_chief_complaint", {
        "chief_complaint_text": "胸闷气短3天",
        "recording_time": "2026-04-08"
    })
    assert valid is True
    assert len(errors) == 0

    valid, errors = matrix.validate_section("admission_chief_complaint", {
        "chief_complaint_text": "胸",
        "recording_time": "2026-04-08"
    })
    assert valid is False
    assert any("长度不足" in e for e in errors)