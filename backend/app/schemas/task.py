from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator

VALID_STATUSES = ("pending", "in_progress", "completed", "archived")


class TaskCreateSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    priority: int = Field(1, ge=1, le=5)
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def title_strip(cls, v: str) -> str:
        return v.strip()


class TaskUpdateSchema(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    status: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    due_date: Optional[datetime] = None

    @field_validator("status")
    @classmethod
    def status_must_be_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_STATUSES:
            raise ValueError(f"status must be one of {VALID_STATUSES}")
        return v

    @field_validator("title")
    @classmethod
    def title_strip(cls, v: Optional[str]) -> Optional[str]:
        return v.strip() if v else v
