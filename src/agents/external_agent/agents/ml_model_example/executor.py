"""Executor for ML Model example agent."""
from typing import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue

from src.agents.external_agent.base.base_executor import BaseExternalAgentExecutor
from src.agents.external_agent.agents.ml_model_example.agent import create_agent


class MLModelExampleExecutor(AgentExecutor):
    """Executor for ML Model example agent."""
    
    def __init__(self, config: dict | None = None):
        """Initialize the executor."""
        print("[DEBUG] Initializing MLModelExampleExecutor")
        
        # Create agent instance
        agent = create_agent()
        
        # Create base executor with agent
        self.base_executor = BaseExternalAgentExecutor(
            agent=agent,
            artifact_name='ml_model_example_result'
        )
        
        print("[DEBUG] MLModelExampleExecutor ready")
    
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


