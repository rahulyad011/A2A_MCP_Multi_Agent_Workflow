"""Executor implementation using external agent framework.

This is a template file. To create a new agent:
1. Copy this template to agents/your_agent_name/executor.py
2. Update the agent_name variable
3. The executor will automatically use the agent from agent.py
"""
from typing import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue

from src.agents.external_agent.base.base_executor import BaseExternalAgentExecutor
from src.agents.external_agent.base.base_agent import BaseExternalAgent
from src.agents.external_agent.utils.agent_factory import AgentFactory
from src.utils.config_loader import ConfigLoader

# Update this to match your agent name
AGENT_NAME = "your_agent_name"


def create_agent() -> BaseExternalAgent:
    """Create an agent instance from configuration."""
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config(AGENT_NAME)
    
    config_dict = {
        'agent_config': agent_config.agent_config,
        'input_transformation': agent_config.agent_config.get('input_transformation', {}),
        'output_transformation': agent_config.agent_config.get('output_transformation', {}),
    }
    
    return AgentFactory.create_agent(config_dict)


class ExternalAgentExecutor(AgentExecutor):
    """Executor for external agent (template).
    
    This executor uses the BaseExternalAgentExecutor which handles
    all the A2A protocol integration.
    """
    
    def __init__(self, config: dict | None = None):
        """Initialize the executor.
        
        Args:
            config: Optional configuration (usually loaded from file)
        """
        print(f"[DEBUG] Initializing ExternalAgentExecutor for {AGENT_NAME}")
        
        # Create agent instance
        agent = create_agent()
        
        # Create base executor with agent
        self.base_executor = BaseExternalAgentExecutor(
            agent=agent,
            artifact_name=f'{AGENT_NAME}_result'
        )
        
        print(f"[DEBUG] ExternalAgentExecutor ready for {AGENT_NAME}")
    
    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Execute the agent (delegates to base executor)."""
        await self.base_executor.execute(context, event_queue)
    
    @override
    async def cancel(
        self, context: RequestContext, event_queue: EventQueue
    ) -> None:
        """Cancel the current task."""
        await self.base_executor.cancel(context, event_queue)
    
    async def cleanup(self) -> None:
        """Cleanup resources."""
        if hasattr(self, 'base_executor'):
            await self.base_executor.cleanup()

