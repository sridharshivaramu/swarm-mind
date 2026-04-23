import os
import json
import subprocess
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from openai import OpenAI

class AgentManager:
    """Manages the creation and execution of sub-agents in the swarm"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY", ""),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        )
        self.agents_dir = "/agents"
        self.max_agents = int(os.getenv("MAX_AGENTS", "10"))
        
    def spawn_agent(self, agent_config: Dict, parent_id: Optional[int] = None) -> Dict:
        """Spawn a new specialized agent in the swarm"""
        
        # Check max agents limit
        existing_agents = self.list_agents()
        if len(existing_agents) >= self.max_agents:
            return {"status": "error", "message": f"Max agents ({self.max_agents}) reached"}
        
        agent_id = str(uuid.uuid4())[:8]
        agent_type = agent_config.get("agent_type", "worker")
        swarm_role = agent_config.get("swarm_role", "worker")
        agent_name = f"{swarm_role}_{agent_type}_{agent_id}"
        
        # Create agent directory
        agent_path = f"{self.agents_dir}/{agent_name}"
        os.makedirs(agent_path, exist_ok=True)
        
        # Generate agent code based on type and role
        agent_code = self._generate_agent_code(agent_config, agent_name)
        
        # Save agent file
        with open(f"{agent_path}/agent.py", "w") as f:
            f.write(agent_code)
            
        # Save config
        config_to_save = agent_config.copy()
        config_to_save["parent_id"] = parent_id
        with open(f"{agent_path}/config.json", "w") as f:
            json.dump(config_to_save, f, indent=2)
            
        return {
            "status": "success",
            "agent_id": agent_name,
            "agent_type": agent_type,
            "swarm_role": swarm_role,
            "path": agent_path,
            "parent_id": parent_id
        }
    
    def _generate_agent_code(self, config: Dict, agent_name: str) -> str:
        """Generate Python code for the specialized agent"""
        agent_type = config.get("agent_type", "worker")
        capabilities = config.get("capabilities", [])
        swarm_role = config.get("swarm_role", "worker")
        
        # Role-specific behavior
        role_methods = ""
        if swarm_role == "queen":
            role_methods = '''
    def spawn_worker(self, task_type: str) -> str:
        """Queen can spawn worker agents"""
        return f"Spawning worker for: {task_type}"
    
    def coordinate_swarm(self, tasks: list) -> dict:
        """Coordinate tasks across the swarm"""
        return {"assigned": len(tasks), "status": "distributed"}
'''
        elif swarm_role == "scout":
            role_methods = '''
    def explore(self, domain: str) -> dict:
        """Scout explores new problem domains"""
        return {"domain": domain, "findings": "Exploration complete"}
    
    def report(self) -> dict:
        """Report findings back to queen"""
        return {"status": "reporting", "data": self.findings}
'''
        elif swarm_role == "builder":
            role_methods = '''
    def construct(self, blueprint: dict) -> dict:
        """Builder constructs solutions from blueprints"""
        return {"blueprint": blueprint, "status": "constructed"}
    
    def validate(self, artifact: dict) -> bool:
        """Validate constructed artifacts"""
        return True
'''
        
        code_template = f'''#!/usr/bin/env python3
"""
Swarm Mind Agent: {agent_name}
Type: {agent_type}
Role: {swarm_role}
Capabilities: {capabilities}
Created: {datetime.now().isoformat()}
"""

import json
import sys
from typing import Dict, Any, List

class SwarmAgent:
    def __init__(self):
        self.name = "{agent_name}"
        self.agent_type = "{agent_type}"
        self.swarm_role = "{swarm_role}"
        self.capabilities = {capabilities}
        
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the assigned task"""
        print(f"🔄 [{self.swarm_role.upper()}] {{self.name}} executing: {{task.get('title', 'Unknown')}}")
        
        result = {{
            "status": "success",
            "agent": self.name,
            "role": self.swarm_role,
            "task": task.get("title"),
            "output": f"Task processed by {{self.swarm_role}} agent"
        }}
        
        print(f"✅ [{self.swarm_role.upper()}] {{self.name}} completed")
        return result
    
{role_methods}

if __name__ == "__main__":
    agent = SwarmAgent()
    
    test_task = {{
        "title": "Test Task",
        "description": f"Testing {{agent.swarm_role}} agent functionality"
    }}
    
    result = agent.execute(test_task)
    print(json.dumps(result, indent=2))
'''
        return code_template
    
    def execute_agent(self, agent_name: str, task: Dict) -> Dict:
        """Execute a task using a specific agent"""
        agent_path = f"{self.agents_dir}/{agent_name}"
        
        if not os.path.exists(agent_path):
            return {"status": "error", "message": f"Agent {agent_name} not found"}
        
        timeout = int(os.getenv("AGENT_TIMEOUT_SECONDS", "300"))
        
        try:
            result = subprocess.run(
                ["python", f"{agent_path}/agent.py"],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "status": "success",
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"status": "error", "message": f"Agent execution timed out after {timeout}s"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def list_agents(self) -> List[Dict]:
        """List all spawned agents in the swarm"""
        agents = []
        if os.path.exists(self.agents_dir):
            for agent_name in os.listdir(self.agents_dir):
                agent_path = f"{self.agents_dir}/{agent_name}"
                config_path = f"{agent_path}/config.json"
                
                if os.path.isdir(agent_path):
                    agent_info = {"name": agent_name, "path": agent_path}
                    
                    if os.path.exists(config_path):
                        with open(config_path, "r") as f:
                            agent_info["config"] = json.load(f)
                    
                    agents.append(agent_info)
        
        return agents
    
    def get_swarm_hierarchy(self) -> Dict:
        """Get the hierarchy of the swarm"""
        agents = self.list_agents()
        
        hierarchy = {
            "queen": [],
            "worker": [],
            "scout": [],
            "builder": []
        }
        
        for agent in agents:
            role = agent.get("config", {}).get("swarm_role", "worker")
            if role in hierarchy:
                hierarchy[role].append(agent["name"])
        
        return hierarchy

# Singleton instance
agent_manager = AgentManager()
