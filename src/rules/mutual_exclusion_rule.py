from pydantic import BaseModel
from typing import List


class MutualExclusionRule(BaseModel):
    rule_id: str
    rule_name: str
    exclusive_groups: List[List[str]]

    def validate(self, field_values: dict) -> tuple[bool, List[str]]:
        errors = []

        for group in self.exclusive_groups:
            filled = [f for f in group if field_values.get(f) and field_values.get(f) != ""]
            if len(filled) > 1:
                errors.append(f"互斥字段组 {self.rule_name} 中以下字段不能同时填写: {', '.join(filled)}")

        return len(errors) == 0, errors