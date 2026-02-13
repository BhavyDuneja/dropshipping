from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

from app.models.agent import AgentStatus, AgentRole


class AgentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: Optional[str] = None


class AgentCreate(AgentBase):
    password: str = Field(..., min_length=6)
    role: AgentRole = AgentRole.AGENT


class AgentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    role: Optional[AgentRole] = None
    is_active: Optional[bool] = None


class AgentResponse(AgentBase):
    id: UUID
    role: AgentRole
    status: AgentStatus
    is_active: bool
    calls_handled: int
    calls_today: int
    avg_call_duration: int
    conversion_rate: float
    avg_rating: float
    last_active_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AgentStatusUpdate(BaseModel):
    status: AgentStatus


class AgentListResponse(BaseModel):
    items: List[AgentResponse]
    total: int


# Transfer related schemas
class TransferRequest(BaseModel):
    call_id: UUID
    customer_name: str
    customer_phone: str
    interest_level: str
    conversation_summary: str
    collected_info: dict
    transcript: List[dict]


class TransferResponse(BaseModel):
    id: UUID
    call_id: UUID
    customer_name: str
    customer_phone: str
    interest_level: str
    conversation_summary: str
    collected_info: dict
    status: str  # pending, accepted, rejected, timeout
    created_at: datetime


class TransferAction(BaseModel):
    transfer_id: UUID
    action: str  # accept, reject
    reason: Optional[str] = None
