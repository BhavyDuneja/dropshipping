from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID

from app.models.call import CallStatus, CallOutcome, CallDirection


class TranscriptMessage(BaseModel):
    speaker: str  # "ai" or "customer"
    text: str
    timestamp: float  # seconds from call start


class CollectedInfo(BaseModel):
    interest_level: Optional[str] = None
    budget: Optional[str] = None
    property_type: Optional[str] = None
    preferred_location: Optional[str] = None
    timeline: Optional[str] = None
    specific_questions: Optional[List[str]] = None


class CallTranscript(BaseModel):
    messages: List[TranscriptMessage]
    summary: Optional[str] = None
    language_detected: Optional[str] = None


class CallResponse(BaseModel):
    id: UUID
    lead_id: Optional[UUID] = None
    campaign_id: Optional[UUID] = None
    phone_number: str
    direction: CallDirection
    status: CallStatus
    outcome: Optional[CallOutcome] = None
    duration_seconds: Optional[int] = None
    recording_url: Optional[str] = None
    transcript: Optional[CallTranscript] = None
    collected_info: Optional[CollectedInfo] = None
    sentiment_score: Optional[float] = None
    transferred_to: Optional[UUID] = None
    transfer_reason: Optional[str] = None
    started_at: Optional[datetime] = None
    answered_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    created_at: datetime

    # Lead details (for display)
    lead_name: Optional[str] = None

    class Config:
        from_attributes = True


class CallListResponse(BaseModel):
    items: List[CallResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class CallFilters(BaseModel):
    campaign_id: Optional[UUID] = None
    status: Optional[CallStatus] = None
    outcome: Optional[CallOutcome] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    search: Optional[str] = None  # Search by phone or lead name
