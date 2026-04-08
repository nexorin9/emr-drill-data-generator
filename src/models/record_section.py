from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime


class RecordSection(BaseModel):
    section_id: str
    section_name: str
    field_values: Dict[str, Any] = Field(default_factory=dict)
    timestamp: Optional[datetime] = None
    completed: bool = False
    defects: List[str] = Field(default_factory=list)

    def get_value(self, field_id: str) -> Any:
        return self.field_values.get(field_id)

    def set_value(self, field_id: str, value: Any):
        self.field_values[field_id] = value

    def mark_completed(self, timestamp: datetime):
        self.completed = True
        self.timestamp = timestamp