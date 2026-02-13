import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Integer, Float, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import enum

from app.models.database import Base


class CallStatus(str, enum.Enum):
    INITIATED = "initiated"
    RINGING = "ringing"
    ANSWERED = "answered"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    TRANSFERRED = "transferred"
    NO_ANSWER = "no_answer"
    BUSY = "busy"


class CallOutcome(str, enum.Enum):
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    CALLBACK = "callback"
    WRONG_NUMBER = "wrong_number"
    VOICEMAIL = "voicemail"
    NO_ANSWER = "no_answer"
    TRANSFERRED = "transferred"
    SCHEDULED = "scheduled"
    INCOMPLETE = "incomplete"


class CallDirection(str, enum.Enum):
    OUTBOUND = "outbound"
    INBOUND = "inbound"


class Call(Base):
    __tablename__ = "calls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Lead and Campaign association
    lead_id = Column(
        UUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    campaign_id = Column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # Call details
    phone_number = Column(String(15), nullable=False)
    direction = Column(SQLEnum(CallDirection), default=CallDirection.OUTBOUND)
    status = Column(SQLEnum(CallStatus), default=CallStatus.INITIATED, index=True)
    outcome = Column(SQLEnum(CallOutcome), nullable=True, index=True)

    # Duration
    duration_seconds = Column(Integer, nullable=True)

    # Recording and Transcript
    recording_url = Column(Text, nullable=True)
    transcript = Column(JSONB, nullable=True)  # Array of {speaker, text, timestamp}

    # AI collected information
    collected_info = Column(JSONB, nullable=True)  # {budget, property_type, timeline, etc.}
    sentiment_score = Column(Float, nullable=True)  # -1 to 1

    # Transfer details
    transferred_to = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="SET NULL"),
        nullable=True
    )
    transfer_reason = Column(Text, nullable=True)

    # Plivo tracking
    plivo_call_id = Column(String(100), nullable=True, unique=True, index=True)

    # Timestamps
    started_at = Column(DateTime, nullable=True)
    answered_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    lead = relationship("Lead", back_populates="calls")
    campaign = relationship("Campaign", back_populates="calls")
    agent = relationship("Agent", back_populates="transferred_calls")

    def __repr__(self):
        return f"<Call {self.id} to {self.phone_number}>"
