from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from decimal import Decimal

from app.models.lead import LeadStatus, PropertyType, Timeline


class LeadBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    budget_min: Optional[Decimal] = None
    budget_max: Optional[Decimal] = None
    property_type: Optional[PropertyType] = None
    preferred_location: Optional[str] = None
    timeline: Optional[Timeline] = None
    source: Optional[str] = None
    notes: Optional[str] = None


class LeadCreate(LeadBase):
    campaign_id: Optional[UUID] = None


class LeadUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    status: Optional[LeadStatus] = None
    budget_min: Optional[Decimal] = None
    budget_max: Optional[Decimal] = None
    property_type: Optional[PropertyType] = None
    preferred_location: Optional[str] = None
    timeline: Optional[Timeline] = None
    campaign_id: Optional[UUID] = None
    source: Optional[str] = None
    notes: Optional[str] = None


class LeadResponse(LeadBase):
    id: UUID
    status: LeadStatus
    campaign_id: Optional[UUID] = None
    call_attempts: str
    last_called_at: Optional[datetime] = None
    next_call_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LeadListResponse(BaseModel):
    items: List[LeadResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class LeadImportRequest(BaseModel):
    campaign_id: Optional[UUID] = None
    leads: List[LeadCreate]


class LeadImportResponse(BaseModel):
    total: int
    imported: int
    duplicates: int
    errors: int
    error_details: List[dict] = []
