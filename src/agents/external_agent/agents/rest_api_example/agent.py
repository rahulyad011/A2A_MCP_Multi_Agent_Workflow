"""REST API example agent using external agent framework."""
from src.agents.external_agent.base.base_agent import BaseExternalAgent
from src.agents.external_agent.utils.agent_factory import AgentFactory
from src.utils.config_loader import ConfigLoader


def create_agent() -> BaseExternalAgent:
    """Create an agent instance from configuration.
    
    Returns:
        BaseExternalAgent instance
    """
    # Load configuration
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config("rest_api_example")
    
    # Convert to dict format expected by factory
    config_dict = {
        'agent_config': agent_config.agent_config,
        'input_transformation': agent_config.agent_config.get('input_transformation', {}),
        'output_transformation': agent_config.agent_config.get('output_transformation', {}),
    }
    
    # Create agent using factory
    agent = AgentFactory.create_agent(config_dict)
    
    return agent


