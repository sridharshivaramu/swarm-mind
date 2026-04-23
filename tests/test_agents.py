"""Tests for Swarm Mind agent functionality"""
import pytest
import json
import os
import sys

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

def test_agent_manager_import():
    """Test that agent_manager can be imported"""
    from agent_manager import agent_manager
    assert agent_manager is not None

def test_swarm_orchestrator_import():
    """Test that swarm_orchestrator can be imported"""
    from swarm_orchestrator import SwarmOrchestrator
    assert SwarmOrchestrator is not None

def test_models_import():
    """Test that models can be imported"""
    from models import Agent, Task, SwarmEvent, AgentStatus, TaskStatus, SwarmRole
    assert Agent is not None
    assert Task is not None
    assert SwarmEvent is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
