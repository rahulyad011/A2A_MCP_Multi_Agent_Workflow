"""Main entry point for external agent server.

This is a template file. To create a new agent:
1. Copy this template to agents/your_agent_name/main.py
2. Update the agent_name variable
3. Create a config file at config/agents/your_agent_name.yaml
4. Run: python agents/your_agent_name/main.py
"""
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

from src.utils.config_loader import ConfigLoader

# Update this to match your agent name
AGENT_NAME = "your_agent_name"

# Import will be updated when copying template
# Uncomment and update the import path:
# from src.agents.external_agent.agents.your_agent_name.executor import ExternalAgentExecutor

# For now, define a placeholder (will be replaced when copying template)
def ExternalAgentExecutor():
    raise NotImplementedError("Please update the import in main.py after copying the template")


def create_agent_card_from_config() -> AgentCard:
    """Create agent card from configuration file.
    
    Returns:
        AgentCard object with agent metadata
    """
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config(AGENT_NAME)
    
    # Convert skills from config
    skills = []
    for skill_data in agent_config.skills:
        skill = AgentSkill(
            id=skill_data.get('id', 'default_skill'),
            name=skill_data.get('name', 'Default Skill'),
            description=skill_data.get('description', 'Agent skill'),
            tags=skill_data.get('tags', []),
            examples=skill_data.get('examples', []),
        )
        skills.append(skill)
    
    # Create agent card
    agent_card = AgentCard(
        name=agent_config.name,
        description=agent_config.description,
        url=agent_config.url,
        version=agent_config.version,
        default_input_modes=agent_config.capabilities.get('input_modes', ['text']),
        default_output_modes=agent_config.capabilities.get('output_modes', ['text']),
        capabilities=AgentCapabilities(
            streaming=agent_config.capabilities.get('streaming', True)
        ),
        skills=skills,
    )
    
    return agent_card


if __name__ == '__main__':
    print(f"[DEBUG] Starting {AGENT_NAME} server...")
    
    # Load configuration
    try:
        agent_card = create_agent_card_from_config()
        print(f"[DEBUG] Agent Card: {agent_card.name}")
        print(f"[DEBUG] Agent URL: {agent_card.url}")
        print(f"[DEBUG] Streaming enabled: {agent_card.capabilities.streaming}")
    except Exception as e:
        print(f"[DEBUG] Warning: Could not load config, using defaults: {e}")
        # Fallback to default configuration
        skill = AgentSkill(
            id='default_skill',
            name='Default Skill',
            description='Agent skill',
            tags=['external'],
            examples=['Example query'],
        )
        
        agent_card = AgentCard(
            name=f'{AGENT_NAME} Agent',
            description=f'External agent: {AGENT_NAME}',
            url=f'http://localhost:10007/',
            version='1.0.0',
            default_input_modes=['text'],
            default_output_modes=['text'],
            capabilities=AgentCapabilities(streaming=True),
            skills=[skill],
        )
    
    # Create request handler with the agent executor
    print("[DEBUG] Creating request handler...")
    request_handler = DefaultRequestHandler(
        agent_executor=ExternalAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )
    
    # Create A2A server application
    print("[DEBUG] Creating A2A server application...")
    server = A2AStarletteApplication(
        agent_card=agent_card, http_handler=request_handler
    )
    
    # Get port from config or use default
    try:
        config_loader = ConfigLoader()
        agent_config = config_loader.load_agent_config(AGENT_NAME)
        port = agent_config.port
    except Exception:
        port = 10007  # Default port
    
    # Start the server
    print(f"[DEBUG] Starting server on http://0.0.0.0:{port}")
    print("=" * 60)
    print(f"🌐 {agent_card.name} is running!")
    print("=" * 60)
    print(f"Access the agent at: http://localhost:{port}")
    print()
    print("💡 This agent uses the external agent framework")
    print("   Configure it in: config/agents/{AGENT_NAME}.yaml")
    print("=" * 60)
    
    import uvicorn
    uvicorn.run(server.build(), host='0.0.0.0', port=port)

