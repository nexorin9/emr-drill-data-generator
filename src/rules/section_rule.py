from pydantic import BaseModel
from typing import List, Optional


class SectionRule(BaseModel):
    section_id: str
    section_name: str
    required: bool = False
    max_age_hours: Optional[int] = None
    min_age_hours: Optional[int] = None
    allowed_before_sections: Optional[List[str]] = None
    allowed_after_sections: Optional[List[str]] = None
    depends_on_sections: Optional[List[str]] = None

    def validate_timing(self, section_data: dict, context: dict) -> tuple[bool, Optional[str]]:
        section_time = section_data.get('timestamp')
        if not section_time:
            return True, None

        if self.max_age_hours:
            pass

        if self.depends_on_sections:
            for dep_section in self.depends_on_sections:
                if dep_section not in section_data.get('completed_sections', []):
                    return False, f"{self.section_name} 必须在完成 {dep_section} 后才能书写"

        return True, None