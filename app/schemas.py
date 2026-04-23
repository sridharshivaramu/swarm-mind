from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from models import AgentStatus, TaskStatus, SwarmRole

class AgentConfig(BaseModel):
    agent_type: str
    capabilities: List[str] = []
    description: Optional[str] = None
    swarm_role: SwarmRole = SwarmRole.WORKER

class AgentSpawnRequest(BaseModel):
    name: str
    config: AgentConfig
    parent_agent_id: Optional[int] = None

class AgentResponse(BaseModel):
    id: int
    name: str
    agent_type: str
    swarm_role: SwarmRole
    status: AgentStatus
    config: Optional[Dict]
    parent_agent_id: Optional[int]
    created_at: datetime
    last_run: Optional[datetime]

class TaskCreate(BaseModel):
    agent_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    input_data: Optional[Dict] = None
    priority: int = 1

class TaskResponse(BaseModel):
    id: int
    agent_id: Optional[int]
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: int
    input_data: Optional[Dict]
    output_data: Optional[Dict]
    created_at: datetime
    completed_at: Optional[datetime]

class SwarmCommand(BaseModel):
    command: str
    parameters: Optional[Dict] = None

class SwarmStatus(BaseModel):
    total_agents: int
    agents_by_role: Dict[str, int]
    agents_by_status: Dict[str, int]
    total_tasks: int
    tasks_by_status: Dict[str, int]
    spawned_agents_count: int
