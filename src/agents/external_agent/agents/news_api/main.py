"""Main entry point for NewsAPI agent server."""
from dotenv import load_dotenv
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

from src.agents.external_agent.agents.news_api.executor import NewsAPIExecutor
from src.utils.config_loader import ConfigLoader

# Load environment variables from .env file
load_dotenv()

AGENT_NAME = "news_api"


def create_agent_card_from_config() -> AgentCard:
    """Create agent card from configuration file."""
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config(AGENT_NAME)
    
    # Convert skills from config
    skills = []
    for skill_data in agent_config.skills:
        skill = AgentSkill(
            id=skill_data.get('id', 'news_query'),
            name=skill_data.get('name', 'News Query'),
            description=skill_data.get('description', 'Get latest news articles'),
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
    print("[DEBUG] Starting NewsAPI Agent server...")
    
    # Load configuration
    try:
        agent_card = create_agent_card_from_config()
        print(f"[DEBUG] Agent Card: {agent_card.name}")
        print(f"[DEBUG] Agent URL: {agent_card.url}")
    except Exception as e:
        print(f"[DEBUG] Warning: Could not load config, using defaults: {e}")
        skill = AgentSkill(
            id='news_query',
            name='News Query',
            description='Get latest news articles about any topic',
            tags=['news', 'api', 'rest', 'newsapi'],
            examples=['Latest news about AI', 'What is happening with technology?'],
        )
        
        agent_card = AgentCard(
            name='NewsAPI Agent',
            description='REST API agent for fetching news from NewsAPI.org',
            url='http://localhost:10012/',
            version='1.0.0',
            default_input_modes=['text'],
            default_output_modes=['text'],
            capabilities=AgentCapabilities(streaming=True),
            skills=[skill],
        )
    
    # Create request handler
    request_handler = DefaultRequestHandler(
        agent_executor=NewsAPIExecutor(),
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
        port = 10012
    
    # Start the server
    print(f"[DEBUG] Starting server on http://0.0.0.0:{port}")
    print("=" * 60)
    print(f"📰 {agent_card.name} is running!")
    print("=" * 60)
    print(f"Access the agent at: http://localhost:{port}")
    print()
    print("💡 This agent uses the external agent framework")
    print("   Configure it in: config/agents/news_api.yaml")
    print()
    print("⚠️  Make sure NEWS_API_KEY is set in .env file")
    print("   Get free API key from: https://newsapi.org/register")
    print("=" * 60)
    
    import uvicorn
    uvicorn.run(server.build(), host='0.0.0.0', port=port)

