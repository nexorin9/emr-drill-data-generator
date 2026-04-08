from pydantic import BaseModel, Field as PydanticField
from typing import Optional, List
from enum import Enum


class FieldType(str, Enum):
    TEXT = "text"
    DATE = "date"
    NUMBER = "number"
    SIGNATURE = "signature"
    SELECT = "select"
    MULTI_SELECT = "multi_select"


class FieldRule(BaseModel):
    section_id: str
    field_id: str
    field_name: str
    field_type: FieldType
    required: bool = False
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    options: Optional[List[str]] = None
    date_format: Optional[str] = None
    allow_future: bool = False
    allow_past: bool = True
    dependency_fields: Optional[List[str]] = None

    def validate_value(self, value: any) -> tuple[bool, Optional[str]]:
        if self.required and (value is None or value == ""):
            return False, f"{self.field_name} 为必填项"

        if value is None or value == "":
            return True, None

        if self.field_type == FieldType.TEXT or self.field_type == FieldType.SIGNATURE:
            if self.min_length and len(str(value)) < self.min_length:
                return False, f"{self.field_name} 长度不足"
            if self.max_length and len(str(value)) > self.max_length:
                return False, f"{self.field_name} 长度超限"

        if self.field_type == FieldType.DATE:
            if not self._is_valid_date(value):
                return False, f"{self.field_name} 日期格式不正确"

        if self.field_type == FieldType.NUMBER:
            try:
                num = float(value)
            except (ValueError, TypeError):
                return False, f"{self.field_name} 应为数字"

        if self.options and value not in self.options:
            return False, f"{self.field_name} 取值不在允许范围内"

        return True, None

    def _is_valid_date(self, value: str) -> bool:
        import re
        date_pattern = r'\d{4}-\d{2}-\d{2}'
        return bool(re.match(date_pattern, str(value)))