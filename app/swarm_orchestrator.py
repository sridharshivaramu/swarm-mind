import os
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from openai import OpenAI

from models import Agent, Task, SwarmEvent, SwarmRole
from agent_manager import agent_manager

class SwarmOrchestrator:
    """Queen bee - orchestrates the entire swarm"""
    
    def __init__(self, db: Session):
        self.db = db
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY", ""),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        )
    
    def initialize_swarm(self) -> Dict:
        """Initialize the swarm with a queen agent"""
        
        # Check if queen already exists
        queen = self.db.query(Agent).filter(Agent.swarm_role == "queen").first()
        if queen:
            return {"status": "already_initialized", "queen_id": queen.id, "queen_name": queen.name}
        
        # Create queen agent
        queen_config = {
            "agent_type": "orchestrator",
            "capabilities": ["spawn", "coordinate", "delegate", "monitor"],
            "description": "Queen agent that orchestrates the swarm",
            "swarm_role": "queen"
        }
        
        spawned = agent_manager.spawn_agent(queen_config)
        
        # Save to database
        db_queen = Agent(
            name="swarm_queen",
            agent_type="orchestrator",
            swarm_role="queen",
            config=queen_config,
            status="idle"
        )
        self.db.add(db_queen)
        self.db.commit()
        self.db.refresh(db_queen)
        
        self._log_event("swarm_initialized", db_queen.id, {"queen": spawned.get("agent_id")})
        
        return {
            "status": "initialized",
            "queen_id": db_queen.id,
            "queen_name": spawned.get("agent_id"),
            "message": "Swarm Mind initialized with Queen agent"
        }
    
    def spawn_worker(self, worker_type: str, capabilities: List[str]) -> Dict:
        """Queen spawns a new worker agent"""
        
        worker_config = {
            "agent_type": worker_type,
            "capabilities": capabilities,
            "description": f"Worker agent specialized in {worker_type}",
            "swarm_role": "worker"
        }
        
        worker_name = f"worker_{worker_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        spawned = agent_manager.spawn_agent(worker_config)
        
        if spawned.get("status") == "error":
            return spawned
        
        db_worker = Agent(
            name=worker_name,
            agent_type=worker_type,
            swarm_role="worker",
            config=worker_config,
            status="idle"
        )
        self.db.add(db_worker)
        self.db.commit()
        self.db.refresh(db_worker)
        
        self._log_event("worker_spawned", db_worker.id, {"worker_type": worker_type})
        
        return {
            "status": "success",
            "worker_id": db_worker.id,
            "worker_name": spawned.get("agent_id"),
            "message": f"Worker agent spawned: {worker_type}"
        }
    
    def get_swarm_status(self) -> Dict:
        """Get comprehensive swarm status"""
        
        agents = self.db.query(Agent).all()
        tasks = self.db.query(Task).all()
        
        agents_by_role = {}
        agents_by_status = {}
        for agent in agents:
            role = agent.swarm_role or "unknown"
            status = agent.status or "unknown"
            agents_by_role[role] = agents_by_role.get(role, 0) + 1
            agents_by_status[status] = agents_by_status.get(status, 0) + 1
        
        tasks_by_status = {}
        for task in tasks:
            status = task.status or "unknown"
            tasks_by_status[status] = tasks_by_status.get(status, 0) + 1
        
        return {
            "total_agents": len(agents),
            "agents_by_role": agents_by_role,
            "agents_by_status": agents_by_status,
            "total_tasks": len(tasks),
            "tasks_by_status": tasks_by_status,
            "ready": True
        }
    
    def _log_event(self, event_type: str, agent_id: Optional[int], details: Dict):
        """Log a swarm event"""
        event = SwarmEvent(
            event_type=event_type,
            agent_id=agent_id,
            details=details
        )
        self.db.add(event)
        self.db.commit()
    
    def delegate_task(self, task_id: int) -> Dict:
        """Delegate a task to available agent"""
        task = self.db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return {"status": "error", "message": "Task not found"}
        
        available_agent = self.db.query(Agent).filter(Agent.status == "idle").first()
        if not available_agent:
            return {"status": "error", "message": "No available agents"}
        
        task.agent_id = available_agent.id
        task.status = "in_progress"
        available_agent.status = "running"
        self.db.commit()
        
        return {"status": "delegated", "task_id": task_id, "agent_id": available_agent.id}
    
    def ai_analyze_task(self, task_description: str) -> Dict:
        """Use AI to analyze task"""
        return {"status": "analyzed", "task": task_description, "suggestion": "Use worker agent"}
