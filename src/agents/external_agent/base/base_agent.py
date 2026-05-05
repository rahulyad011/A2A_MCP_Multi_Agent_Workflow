"""Base agent class for external agents."""
import json
from abc import abstractmethod
from typing import Any, AsyncGenerator, Dict, Optional

from src.agents.external_agent.base.base_handler import BaseHandler


class BaseExternalAgent:
    """Base class for external agents.
    
    This class provides common functionality for all external agents:
    - Configuration management
    - Input/output transformation
    - Error handling
    - Response streaming
    """
    
    def __init__(self, config: Dict[str, Any], handler: BaseHandler):
        """Initialize the base external agent.
        
        Args:
            config: Agent configuration dictionary
            handler: Handler instance that implements the core logic
        """
        print(f"[DEBUG] Initializing BaseExternalAgent")
        
        self.config = config
        self.handler = handler
        
        # Extract transformation configs
        self.input_transformation = config.get('input_transformation', {})
        self.output_transformation = config.get('output_transformation', {})
        
        print("[DEBUG] BaseExternalAgent initialized")
    
    async def initialize(self) -> None:
        """Initialize the agent and its handler.
        
        This should be called after instantiation to perform async initialization.
        """
        print("[DEBUG] Initializing agent handler...")
        await self.handler.initialize()
        print("[DEBUG] Agent handler initialized")
    
    def _transform_input(self, query: str) -> Any:
        """Transform input query based on configuration.
        
        Args:
            query: Input query string
            
        Returns:
            Transformed input (can be dict, str, or other types)
        """
        transform_type = self.input_transformation.get('type', 'auto')
        
        if transform_type == 'json':
            # Try to parse as JSON
            try:
                return json.loads(query.strip())
            except json.JSONDecodeError:
                return {'query': query}
        
        elif transform_type == 'text':
            # Return as plain text
            return query
        
        elif transform_type == 'custom':
            # Custom transformation (should be implemented by subclass)
            return self._custom_input_transform(query)
        
        elif transform_type == 'none':
            # No transformation
            return query
        
        else:  # 'auto' - try to detect format
            # Try JSON first
            try:
                data = json.loads(query.strip())
                if isinstance(data, dict):
                    return data
            except json.JSONDecodeError:
                pass
            
            # Try space-separated numeric values
            if all(part.replace('.', '').replace('-', '').isdigit() for part in query.split()):
                values = [float(x) for x in query.split()]
                return {'features': values}
            
            # Default: return as dict with query key
            return {'query': query, 'text': query}
    
    def _transform_output(self, handler_response: Dict[str, Any]) -> str:
        """Transform handler response to formatted string.
        
        Args:
            handler_response: Response from handler
            
        Returns:
            Formatted string for A2A response
        """
        transform_type = self.output_transformation.get('type', 'auto')
        
        if transform_type == 'format':
            # Use format template
            template = self.output_transformation.get('format_template', '{result}')
            try:
                return template.format(**handler_response)
            except (KeyError, ValueError):
                # Fallback to JSON if formatting fails
                return json.dumps(handler_response, indent=2)
        
        elif transform_type == 'json':
            # Return as JSON string
            return json.dumps(handler_response, indent=2)
        
        elif transform_type == 'custom':
            # Custom transformation (should be implemented by subclass)
            return self._custom_output_transform(handler_response)
        
        elif transform_type == 'none':
            # Return as-is (if it's already a string)
            if isinstance(handler_response, str):
                return handler_response
            return json.dumps(handler_response, indent=2)
        
        else:  # 'auto' - smart formatting
            return self._auto_format_output(handler_response)
    
    def _auto_format_output(self, response: Dict[str, Any]) -> str:
        """Automatically format output based on response structure.
        
        Args:
            response: Handler response dictionary
            
        Returns:
            Formatted string
        """
        # Format prediction response
        if 'prediction' in response:
            result = f"**Prediction:** {response['prediction']}\n"
            if 'confidence' in response:
                result += f"**Confidence:** {response['confidence']:.2%}\n"
            if 'probabilities' in response:
                result += "\n**Probabilities:**\n"
                for label, prob in response['probabilities'].items():
                    result += f"- {label}: {prob:.2%}\n"
            return result
        
        # Format result response
        if 'result' in response:
            return f"**Result:** {response['result']}\n"
        
        # Format error response
        if 'error' in response:
            error_msg = f"❌ **Error**\n\n{response['error']}\n"
            if 'details' in response:
                error_msg += f"\n**Details:** {response['details']}\n"
            return error_msg
        
        # Default: Pretty print JSON
        return json.dumps(response, indent=2)
    
    def _custom_input_transform(self, query: str) -> Any:
        """Custom input transformation (override in subclass if needed).
        
        Args:
            query: Input query string
            
        Returns:
            Transformed input
        """
        return query
    
    def _custom_output_transform(self, response: Dict[str, Any]) -> str:
        """Custom output transformation (override in subclass if needed).
        
        Args:
            response: Handler response
            
        Returns:
            Formatted string
        """
        return json.dumps(response, indent=2)
    
    async def stream_response(self, query: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream the agent response back to the client.
        
        This method is called by the A2A executor to get the response.
        It handles:
        - Input transformation
        - Handler processing
        - Output transformation
        - Error handling
        - Response streaming
        
        Args:
            query: User query string
            
        Yields:
            Dict with 'content' (str) and 'done' (bool) keys
        """
        print(f"[DEBUG] BaseExternalAgent processing query: '{query}'")
        
        try:
            # Transform input
            transformed_input = self._transform_input(query)
            
            # Process with handler
            # If handler expects string, convert back
            if isinstance(transformed_input, dict):
                handler_query = json.dumps(transformed_input)
            else:
                handler_query = str(transformed_input)
            
            handler_response = await self.handler.process(handler_query)
            
            # Transform output
            formatted_response = self._transform_output(handler_response)
            
            # Stream response
            yield {'content': formatted_response, 'done': False}
            yield {'content': '', 'done': True}
            
        except Exception as e:
            print(f"[DEBUG] Error in BaseExternalAgent: {e}")
            import traceback
            traceback.print_exc()
            
            error_msg = (
                f"❌ **Error**\n\n"
                f"An error occurred while processing your request: {str(e)}\n\n"
                f"Please check the configuration and try again.\n"
            )
            yield {'content': error_msg, 'done': False}
            yield {'content': '', 'done': True}
    
    async def cleanup(self) -> None:
        """Cleanup resources."""
        print("[DEBUG] Cleaning up BaseExternalAgent")
        if self.handler:
            await self.handler.cleanup()


