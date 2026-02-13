import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Numeric, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.models.database import Base


class LeadStatus(str, enum.Enum):
    NEW = "new"
    CALLED = "called"
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    SCHEDULED = "scheduled"
    CONVERTED = "converted"
    INVALID = "invalid"


class PropertyType(str, enum.Enum):
    APARTMENT = "apartment"
    VILLA = "villa"
    PLOT = "plot"
    COMMERCIAL = "commercial"
    OTHER = "other"


class Timeline(str, enum.Enum):
    IMMEDIATE = "immediate"
    ONE_TO_THREE_MONTHS = "1-3 months"
    THREE_TO_SIX_MONTHS = "3-6 months"
    SIX_PLUS_MONTHS = "6+ months"
    UNDECIDED = "undecided"


class Lead(Base):
    __tablename__ = "leads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    phone = Column(String(15), nullable=False, index=True)
    email = Column(String(255), nullable=True)

    status = Column(
        SQLEnum(LeadStatus),
        default=LeadStatus.NEW,
        nullable=False,
        index=True
    )

    # Property preferences
    budget_min = Column(Numeric(15, 2), nullable=True)
    budget_max = Column(Numeric(15, 2), nullable=True)
    property_type = Column(SQLEnum(PropertyType), nullable=True)
    preferred_location = Column(Text, nullable=True)
    timeline = Column(SQLEnum(Timeline), nullable=True)

    # Campaign association
    campaign_id = Column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # Source and notes
    source = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)

    # Call tracking
    call_attempts = Column(String(50), default="0")
    last_called_at = Column(DateTime, nullable=True)
    next_call_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    campaign = relationship("Campaign", back_populates="leads")
    calls = relationship("Call", back_populates="lead", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Lead {self.name} ({self.phone})>"
