from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    school_id: str = Field(min_length=1)
    admission_no: str = Field(min_length=1, max_length=32)
    full_name: str = Field(min_length=1, max_length=120)
    class_id: str = Field(min_length=1)
    section_id: str = Field(min_length=1)
    roll_no: str = Field(min_length=1, max_length=20)
    gender: str = Field(min_length=1, max_length=16)
    dob: date


class StudentUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    class_id: str | None = None
    section_id: str | None = None
    roll_no: str | None = Field(default=None, min_length=1, max_length=20)
    status: str | None = None


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    school_id: str
    admission_no: str
    full_name: str
    class_id: str
    section_id: str
    roll_no: str
    gender: str
    dob: date
    status: str


class StudentListResponse(BaseModel):
    items: list[StudentOut]
    total: int
    page: int
    page_size: int
