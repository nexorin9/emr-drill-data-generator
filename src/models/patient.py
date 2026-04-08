from pydantic import BaseModel
from typing import Optional
import random
from datetime import datetime, timedelta


class Patient(BaseModel):
    patient_id: str
    name: str
    gender: str
    age: int
    id_number: str
    admission_time: datetime
    discharge_time: Optional[datetime] = None
    department: str
    ward: str
    bed_number: str
    admitting_doctor: str
    chief_complaint: str

    @classmethod
    def generate_fake(cls) -> 'Patient':
        genders = ['男', '女']
        departments = ['心内科', '呼吸内科', '消化内科', '神经内科', '骨科', '普外科', '泌尿外科']
        names = ['张伟', '王芳', '李明', '刘洋', '陈静', '杨勇', '赵丽', '黄强', '周敏', '吴涛']

        admission_time = datetime.now() - timedelta(days=random.randint(1, 30))

        return cls(
            patient_id=f"P{random.randint(100000, 999999)}",
            name=random.choice(names),
            gender=random.choice(genders),
            age=random.randint(18, 85),
            id_number=f"{random.randint(110000, 659000) + 19000000}{random.randint(19500101, 20051231)}",
            admission_time=admission_time,
            department=random.choice(departments),
            ward=f"{random.randint(1, 10)}病区",
            bed_number=f"{random.randint(1, 50)}床",
            admitting_doctor=f"Dr.{random.choice(names)}",
            chief_complaint="胸闷、气短3天，加重1天"
        )