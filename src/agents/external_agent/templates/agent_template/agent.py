"""Agent implementation using external agent framework.

This is a template file. To create a new agent:
1. Copy this template to agents/your_agent_name/agent.py
2. Update the agent_name variable
3. The agent will be automatically created from configuration
"""
from src.agents.external_agent.base.base_agent import BaseExternalAgent
from src.agents.external_agent.utils.agent_factory import AgentFactory
from src.utils.config_loader import ConfigLoader


def create_agent(agent_name: str) -> BaseExternalAgent:
    """Create an agent instance from configuration.
    
    Args:
        agent_name: Name of the agent (config file name without .yaml)
        
    Returns:
        BaseExternalAgent instance
    """
    # Load configuration
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config(agent_name)
    
    # Convert to dict format expected by factory
    config_dict = {
        'agent_config': agent_config.agent_config,
        'input_transformation': agent_config.agent_config.get('input_transformation', {}),
        'output_transformation': agent_config.agent_config.get('output_transformation', {}),
    }
    
    # Create agent using factory
    agent = AgentFactory.create_agent(config_dict)
    
    return agent


