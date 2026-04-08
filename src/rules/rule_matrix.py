import yaml
import json
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import ValidationError

from .field_rule import FieldRule, FieldType
from .section_rule import SectionRule
from .mutual_exclusion_rule import MutualExclusionRule


class RuleMatrix:
    def __init__(self):
        self.field_rules: Dict[str, List[FieldRule]] = {}
        self.section_rules: Dict[str, SectionRule] = {}
        self.mutual_exclusion_rules: List[MutualExclusionRule] = []
        self.sections_order: List[str] = []

    @classmethod
    def from_yaml(cls, yaml_path: str) -> 'RuleMatrix':
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        return cls._parse_config(data)

    @classmethod
    def from_json(cls, json_path: str) -> 'RuleMatrix':
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls._parse_config(data)

    @classmethod
    def _parse_config(cls, data: dict) -> 'RuleMatrix':
        matrix = cls()

        sections = data.get('sections', [])
        for section in sections:
            section_id = section['section_id']
            matrix.sections_order.append(section_id)

            section_rule = SectionRule(
                section_id=section_id,
                section_name=section['section_name'],
                required=section.get('required', False),
                max_age_hours=section.get('max_age_hours'),
                min_age_hours=section.get('min_age_hours'),
                allowed_before_sections=section.get('allowed_before_sections'),
                allowed_after_sections=section.get('allowed_after_sections'),
                depends_on_sections=section.get('depends_on_sections')
            )
            matrix.section_rules[section_id] = section_rule

            matrix.field_rules[section_id] = []
            for field in section.get('fields', []):
                field_type = FieldType(field.get('type', 'text'))
                field_rule = FieldRule(
                    section_id=section_id,
                    field_id=field['field_id'],
                    field_name=field['field_name'],
                    field_type=field_type,
                    required=field.get('required', False),
                    min_length=field.get('min_length'),
                    max_length=field.get('max_length'),
                    options=field.get('options'),
                    date_format=field.get('date_format', '%Y-%m-%d'),
                    allow_future=field.get('allow_future', False),
                    allow_past=field.get('allow_past', True),
                    dependency_fields=field.get('dependency_fields')
                )
                matrix.field_rules[section_id].append(field_rule)

        for rule in data.get('mutual_exclusion_rules', []):
            matrix.mutual_exclusion_rules.append(
                MutualExclusionRule(**rule)
            )

        return matrix

    def get_section_fields(self, section_id: str) -> List[FieldRule]:
        return self.field_rules.get(section_id, [])

    def get_required_fields(self, section_id: str) -> List[FieldRule]:
        return [f for f in self.get_section_fields(section_id) if f.required]

    def validate_section(self, section_id: str, field_values: dict) -> tuple[bool, List[str]]:
        errors = []

        for field_rule in self.get_section_fields(section_id):
            value = field_values.get(field_rule.field_id)
            valid, msg = field_rule.validate_value(value)
            if not valid:
                errors.append(msg)

        for exclusion_rule in self.mutual_exclusion_rules:
            valid, errs = exclusion_rule.validate(field_values)
            errors.extend(errs)

        return len(errors) == 0, errors

    def get_all_required_sections(self) -> List[str]:
        return [sid for sid, rule in self.section_rules.items() if rule.required]