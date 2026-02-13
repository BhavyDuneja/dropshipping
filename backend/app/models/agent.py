import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Float, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.models.database import Base


class AgentStatus(str, enum.Enum):
    ONLINE = "online"
    BUSY = "busy"
    AWAY = "away"
    OFFLINE = "offline"


class AgentRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    AGENT = "agent"


class Agent(Base):
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Basic info
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(15), nullable=True)

    # Authentication
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)

    # Role and status
    role = Column(SQLEnum(AgentRole), default=AgentRole.AGENT)
    status = Column(SQLEnum(AgentStatus), default=AgentStatus.OFFLINE, index=True)

    # Performance stats
    calls_handled = Column(Integer, default=0)
    calls_today = Column(Integer, default=0)
    avg_call_duration = Column(Integer, default=0)  # seconds
    conversion_rate = Column(Float, default=0.0)  # percentage
    avg_rating = Column(Float, default=0.0)  # 1-5 scale

    # Session tracking
    last_active_at = Column(DateTime, nullable=True)
    current_call_id = Column(UUID(as_uuid=True), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    transferred_calls = relationship("Call", back_populates="agent")

    def __repr__(self):
        return f"<Agent {self.name} ({self.email})>"
