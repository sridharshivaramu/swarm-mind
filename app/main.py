from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import create_engine, text
import os
from datetime import datetime

from database import SessionLocal, engine, Base
from models import Agent, Task

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="🧠 Swarm Mind", version="1.0.0")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "swarm-mind"}

@app.get("/")
def root():
    return {"message": "🧠 Swarm Mind - Hyperagent System", "docs": "/docs"}

@app.get("/db-test")
def db_test():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            return {"database": "connected", "result": result.scalar()}
    except Exception as e:
        return {"database": "error", "message": str(e)}

@app.get("/info")
def info():
    return {
        "database_url": os.getenv("DATABASE_URL", "")[:30] + "...",
        "python_version": os.sys.version.split()[0]
    }

@app.post("/swarm/initialize")
def initialize_swarm(db: Session = Depends(get_db)):
    queen = db.query(Agent).filter(Agent.swarm_role == "queen").first()
    if queen:
        return {"status": "already_initialized", "queen_id": queen.id, "queen_name": queen.name}
    
    queen = Agent(
        name="swarm_queen",
        agent_type="orchestrator",
        swarm_role="queen",
        config={"role": "queen", "capabilities": ["spawn", "coordinate"]},
        status="idle"
    )
    db.add(queen)
    db.commit()
    db.refresh(queen)
    return {"status": "initialized", "queen_id": queen.id, "queen_name": queen.name}

@app.get("/swarm/status")
def swarm_status(db: Session = Depends(get_db)):
    agents = db.query(Agent).all()
    tasks = db.query(Task).all()
    
    agents_by_role = {}
    for a in agents:
        role = a.swarm_role or "unknown"
        agents_by_role[role] = agents_by_role.get(role, 0) + 1
    
    return {
        "total_agents": len(agents),
        "agents_by_role": agents_by_role,
        "total_tasks": len(tasks),
        "ready": True
    }

@app.get("/agents")
def list_agents(db: Session = Depends(get_db)):
    agents = db.query(Agent).all()
    return [{"id": a.id, "name": a.name, "agent_type": a.agent_type, "swarm_role": a.swarm_role, "status": a.status} for a in agents]

@app.post("/agents/spawn")
def spawn_agent(agent_type: str, swarm_role: str = "worker", db: Session = Depends(get_db)):
    agent_name = f"{swarm_role}_{agent_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    new_agent = Agent(
        name=agent_name,
        agent_type=agent_type,
        swarm_role=swarm_role,
        config={"type": agent_type, "role": swarm_role},
        status="idle"
    )
    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)
    return {"status": "spawned", "agent_id": new_agent.id, "agent_name": new_agent.name}

@app.post("/tasks")
def create_task(title: str, description: str = "", priority: int = 1, db: Session = Depends(get_db)):
    task = Task(title=title, description=description, priority=priority, status="pending")
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"status": "created", "task_id": task.id, "title": task.title}

@app.get("/tasks")
def list_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    return [{"id": t.id, "title": t.title, "status": t.status, "priority": t.priority} for t in tasks]
