from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator

class AppointmentCreate(BaseModel):
    name: str
    phone_number: str
    appointment_date: datetime

    @field_validator("name", "phone_number")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be empty")
        return value

class AppointmentResponse(BaseModel):
    id: int
    name: str
    phone_number: str
    appointment_date: datetime
    model_config = ConfigDict(from_attributes=True)
