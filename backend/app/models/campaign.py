import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Integer, Enum as SQLEnum, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import enum

from app.models.database import Base


class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    status = Column(
        SQLEnum(CampaignStatus),
        default=CampaignStatus.DRAFT,
        nullable=False,
        index=True
    )

    # AI Configuration
    script_prompt = Column(Text, nullable=True)  # System prompt for AI
    knowledge_base = Column(JSONB, nullable=True)  # FAQ and property info

    # Schedule configuration
    # {"days": [0,1,2,3,4], "slots": [{"start": "11:00", "end": "13:30"}, {"start": "18:00", "end": "20:00"}]}
    schedule = Column(JSONB, nullable=True)

    # Retry configuration
    # {"max_attempts": 2, "retry_after_hours": 24, "retry_on": ["no_answer", "busy"]}
    retry_config = Column(JSONB, nullable=True)

    # Phone numbers to use
    phone_numbers = Column(ARRAY(String), nullable=True)

    # Limits
    daily_limit = Column(Integer, default=1000)
    calls_made_today = Column(Integer, default=0)
    total_calls_made = Column(Integer, default=0)

    # Stats
    total_leads = Column(Integer, default=0)
    leads_called = Column(Integer, default=0)
    leads_interested = Column(Integer, default=0)
    meetings_scheduled = Column(Integer, default=0)

    # Timestamps
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    leads = relationship("Lead", back_populates="campaign")
    calls = relationship("Call", back_populates="campaign")

    def __repr__(self):
        return f"<Campaign {self.name}>"
