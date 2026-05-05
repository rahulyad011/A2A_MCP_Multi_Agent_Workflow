"""Factory for creating external agents from configuration."""
from typing import Any, Dict

from src.agents.external_agent.base.base_agent import BaseExternalAgent
from src.agents.external_agent.base.base_handler import BaseHandler
from src.agents.external_agent.handlers.external_api_handler import ExternalAPIHandler
from src.agents.external_agent.handlers.ml_model_handler import MLModelHandler
from src.agents.external_agent.handlers.rest_api_handler import RestAPIHandler
from src.agents.external_agent.handlers.software_service_handler import SoftwareServiceHandler


class AgentFactory:
    """Factory for creating external agents from configuration."""
    
    HANDLER_MAP = {
        'rest_api': RestAPIHandler,
        'ml_model': MLModelHandler,
        'software_service': SoftwareServiceHandler,
        'external_api': ExternalAPIHandler,
    }
    
    @classmethod
    def create_handler(cls, agent_type: str, handler_config: Dict[str, Any]) -> BaseHandler:
        """Create a handler instance based on agent type.
        
        Args:
            agent_type: Type of agent (rest_api, ml_model, etc.)
            handler_config: Handler-specific configuration
            
        Returns:
            Handler instance
            
        Raises:
            ValueError: If agent type is not supported
        """
        if agent_type not in cls.HANDLER_MAP:
            raise ValueError(
                f"Unsupported agent type: {agent_type}. "
                f"Supported types: {list(cls.HANDLER_MAP.keys())}"
            )
        
        handler_class = cls.HANDLER_MAP[agent_type]
        print(f"[DEBUG] Creating {agent_type} handler")
        return handler_class(handler_config)
    
    @classmethod
    def create_agent(cls, config: Dict[str, Any]) -> BaseExternalAgent:
        """Create an external agent from configuration.
        
        Args:
            config: Full agent configuration dictionary with:
                - agent_config.agent_type: Type of agent
                - agent_config.handler_config: Handler configuration
                - agent_config.input_transformation: Input transformation config
                - agent_config.output_transformation: Output transformation config
        
        Returns:
            BaseExternalAgent instance
        """
        agent_config = config.get('agent_config', {})
        agent_type = agent_config.get('agent_type')
        
        if not agent_type:
            raise ValueError("agent_type is required in agent_config")
        
        handler_config = agent_config.get('handler_config', {})
        
        # Create handler
        handler = cls.create_handler(agent_type, handler_config)
        
        # Create agent with handler
        agent = BaseExternalAgent(config, handler)
        
        print(f"[DEBUG] Created {agent_type} agent")
        return agent
    
    @classmethod
    def get_supported_types(cls) -> list[str]:
        """Get list of supported agent types.
        
        Returns:
            List of supported agent type names
        """
        return list(cls.HANDLER_MAP.keys())


