from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

from app.models.campaign import CampaignStatus


class TimeSlot(BaseModel):
    start: str = Field(..., pattern=r"^([01]?[0-9]|2[0-3]):[0-5][0-9]$")  # HH:MM
    end: str = Field(..., pattern=r"^([01]?[0-9]|2[0-3]):[0-5][0-9]$")


class ScheduleConfig(BaseModel):
    days: List[int] = [0, 1, 2, 3, 4]  # 0=Monday, 6=Sunday
    slots: List[TimeSlot] = [
        TimeSlot(start="11:00", end="13:30"),
        TimeSlot(start="18:00", end="20:00")
    ]


class RetryConfig(BaseModel):
    max_attempts: int = 2
    retry_after_hours: int = 24
    retry_on: List[str] = ["no_answer", "busy"]


class CampaignBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    script_prompt: Optional[str] = None
    knowledge_base: Optional[dict] = None
    schedule: Optional[ScheduleConfig] = None
    retry_config: Optional[RetryConfig] = None
    phone_numbers: Optional[List[str]] = None
    daily_limit: int = 1000


class CampaignCreate(CampaignBase):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[CampaignStatus] = None
    script_prompt: Optional[str] = None
    knowledge_base: Optional[dict] = None
    schedule: Optional[ScheduleConfig] = None
    retry_config: Optional[RetryConfig] = None
    phone_numbers: Optional[List[str]] = None
    daily_limit: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignResponse(CampaignBase):
    id: UUID
    status: CampaignStatus
    calls_made_today: int
    total_calls_made: int
    total_leads: int
    leads_called: int
    leads_interested: int
    meetings_scheduled: int
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CampaignListResponse(BaseModel):
    items: List[CampaignResponse]
    total: int


class CampaignStats(BaseModel):
    campaign_id: UUID
    total_leads: int
    leads_called: int
    leads_interested: int
    leads_not_interested: int
    meetings_scheduled: int
    conversion_rate: float
    avg_call_duration: float
