"""Base executor for external agents."""
from typing import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import (
    TaskArtifactUpdateEvent,
    TaskState,
    TaskStatus,
    TaskStatusUpdateEvent,
)
from a2a.utils import new_text_artifact

from src.agents.external_agent.base.base_agent import BaseExternalAgent


class BaseExternalAgentExecutor(AgentExecutor):
    """Base executor for external agents.
    
    This executor bridges the BaseExternalAgent with the A2A protocol.
    It handles:
    - Extracting user input from A2A context
    - Calling the agent's stream_response method
    - Streaming responses back via A2A event queue
    - Managing task lifecycle
    """
    
    def __init__(self, agent: BaseExternalAgent, artifact_name: str = 'external_agent_result'):
        """Initialize the executor with an external agent.
        
        Args:
            agent: BaseExternalAgent instance
            artifact_name: Name for the artifact in A2A events
        """
        print("[DEBUG] Initializing BaseExternalAgentExecutor")
        self.agent = agent
        self.artifact_name = artifact_name
        print("[DEBUG] BaseExternalAgentExecutor ready")
    
    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Execute the external agent with the given context.
        
        This method:
        1. Extracts user input from A2A context
        2. Calls agent's stream_response method
        3. Streams responses back via A2A event queue
        4. Sends completion status
        
        Args:
            context: Request context containing the user query
            event_queue: Queue for sending events back to the client
        """
        print(f"[DEBUG] BaseExternalAgentExecutor.execute() called")
        print(f"[DEBUG] Context ID: {context.context_id}")
        print(f"[DEBUG] Task ID: {context.task_id}")
        
        # Extract user input from A2A context
        query = context.get_user_input()
        print(f"[DEBUG] User query: '{query}'")
        
        if not context.message:
            print("[DEBUG] ERROR: No message provided in context")
            raise Exception('No message provided')
        
        # Ensure agent is initialized
        if not self.agent.handler.is_initialized():
            print("[DEBUG] Agent not initialized, initializing now...")
            await self.agent.initialize()
        
        # Stream response from agent
        print("[DEBUG] Starting to stream response from external agent")
        async for event in self.agent.stream_response(query):
            print(f"[DEBUG] Streaming chunk: done={event['done']}, content_length={len(event['content'])}")
            
            # Create artifact update event for A2A protocol
            message = TaskArtifactUpdateEvent(
                context_id=context.context_id,  # type: ignore
                task_id=context.task_id,  # type: ignore
                artifact=new_text_artifact(
                    name=self.artifact_name,
                    text=event['content'],
                ),
            )
            await event_queue.enqueue_event(message)
            
            if event['done']:
                print("[DEBUG] Streaming complete")
                break
        
        # Send completion status
        print("[DEBUG] Sending task completion status")
        status = TaskStatusUpdateEvent(
            context_id=context.context_id,  # type: ignore
            task_id=context.task_id,  # type: ignore
            status=TaskStatus(state=TaskState.completed),
            final=True,
        )
        await event_queue.enqueue_event(status)
        print("[DEBUG] BaseExternalAgentExecutor.execute() finished")
    
    @override
    async def cancel(
        self, context: RequestContext, event_queue: EventQueue
    ) -> None:
        """Cancel the current task (not supported)."""
        print("[DEBUG] BaseExternalAgentExecutor.cancel() called - not supported")
        raise Exception('cancel not supported')
    
    async def cleanup(self) -> None:
        """Cleanup resources."""
        if hasattr(self, 'agent') and self.agent:
            await self.agent.cleanup()


