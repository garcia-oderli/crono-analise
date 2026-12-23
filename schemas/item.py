from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class TimeEntryCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = "general"
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    standard_time_seconds: Optional[float] = None
    tags: Optional[str] = None


class TimeEntryUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    standard_time_seconds: Optional[float] = None
    tags: Optional[str] = None


class TimeEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    standard_time_seconds: Optional[float] = None
    tags: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
