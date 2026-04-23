from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base
import enum

class AgentStatus(str, enum.Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SPAWNING = "spawning"

class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    DELEGATED = "delegated"

class SwarmRole(str, enum.Enum):
    QUEEN = "queen"      # Match database lowercase
    WORKER = "worker"
    SCOUT = "scout"
    BUILDER = "builder"

class Agent(Base):
    __tablename__ = "agents"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    agent_type = Column(String(50), nullable=False)
    swarm_role = Column(String(50), default="worker")
    status = Column(String(50), default="idle")
    config = Column(JSON)
    parent_agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_run = Column(DateTime(timezone=True), nullable=True)
    
    children = relationship("Agent", backref="parent", remote_side=[id])
    tasks = relationship("Task", back_populates="agent")

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    input_data = Column(JSON)
    output_data = Column(JSON)
    status = Column(String(50), default="pending")
    priority = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    agent = relationship("Agent", back_populates="tasks")

class SwarmEvent(Base):
    __tablename__ = "swarm_events"
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    details = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
