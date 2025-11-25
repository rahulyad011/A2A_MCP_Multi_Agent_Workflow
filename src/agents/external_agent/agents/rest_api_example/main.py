"""Main entry point for REST API example agent server."""
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

from src.agents.external_agent.agents.rest_api_example.executor import RestAPIExampleExecutor
from src.utils.config_loader import ConfigLoader

AGENT_NAME = "rest_api_example"


def create_agent_card_from_config() -> AgentCard:
    """Create agent card from configuration file."""
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config(AGENT_NAME)
    
    # Convert skills from config
    skills = []
    for skill_data in agent_config.skills:
        skill = AgentSkill(
            id=skill_data.get('id', 'rest_api'),
            name=skill_data.get('name', 'REST API'),
            description=skill_data.get('description', 'Call REST API endpoints'),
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
    print("[DEBUG] Starting REST API Example Agent server...")
    
    # Load configuration
    try:
        agent_card = create_agent_card_from_config()
        print(f"[DEBUG] Agent Card: {agent_card.name}")
        print(f"[DEBUG] Agent URL: {agent_card.url}")
    except Exception as e:
        print(f"[DEBUG] Warning: Could not load config, using defaults: {e}")
        skill = AgentSkill(
            id='rest_api',
            name='REST API',
            description='Call REST API endpoints',
            tags=['api', 'rest', 'http'],
            examples=['Query API', 'Call endpoint'],
        )
        
        agent_card = AgentCard(
            name='REST API Example Agent',
            description='Example REST API agent using external agent framework',
            url='http://localhost:10008/',
            version='1.0.0',
            default_input_modes=['text'],
            default_output_modes=['text'],
            capabilities=AgentCapabilities(streaming=True),
            skills=[skill],
        )
    
    # Create request handler
    request_handler = DefaultRequestHandler(
        agent_executor=RestAPIExampleExecutor(),
        task_store=InMemoryTaskStore(),
    )
    
    # Create A2A server application
    server = A2AStarletteApplication(
        agent_card=agent_card, http_handler=request_handler
    )
    
    # Get port from config
    try:
        config_loader = ConfigLoader()
        agent_config = config_loader.load_agent_config(AGENT_NAME)
        port = agent_config.port
    except Exception:
        port = 10008
    
    # Start the server
    print(f"[DEBUG] Starting server on http://0.0.0.0:{port}")
    print("=" * 60)
    print(f"🌐 {agent_card.name} is running!")
    print("=" * 60)
    print(f"Access the agent at: http://localhost:{port}")
    print()
    print("💡 This is an example REST API agent using the external agent framework")
    print("   Configure it in: config/agents/rest_api_example.yaml")
    print("=" * 60)
    
    import uvicorn
    uvicorn.run(server.build(), host='0.0.0.0', port=port)


