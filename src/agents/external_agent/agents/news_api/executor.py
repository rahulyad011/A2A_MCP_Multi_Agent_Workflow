"""Executor for NewsAPI agent."""
from typing import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue

from src.agents.external_agent.base.base_executor import BaseExternalAgentExecutor
from src.agents.external_agent.agents.news_api.agent import create_agent


class NewsAPIExecutor(AgentExecutor):
    """Executor for NewsAPI agent."""
    
    def __init__(self, config: dict | None = None):
        """Initialize the executor."""
        print("[DEBUG] Initializing NewsAPIExecutor")
        
        # Create agent instance
        agent = create_agent()
        
        # Create base executor with agent
        self.base_executor = BaseExternalAgentExecutor(
            agent=agent,
            artifact_name='news_api_result'
        )
        
        print("[DEBUG] NewsAPIExecutor ready")
    
    async def initialize(self):
        """Initialize the agent (called by A2A framework)."""
        if hasattr(self, 'base_executor'):
            await self.base_executor.initialize()
    
    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Execute the agent."""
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

