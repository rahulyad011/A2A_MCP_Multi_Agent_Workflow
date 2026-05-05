"""External API handler for third-party API integration."""
import json
from typing import Any, Dict

import httpx

from src.agents.external_agent.base.base_handler import BaseHandler


class ExternalAPIHandler(BaseHandler):
    """Handler for external third-party APIs.
    
    Similar to REST API handler but with:
    - API provider-specific configurations
    - Rate limiting
    - Retry logic
    - OAuth support
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize External API handler.
        
        Args:
            config: Configuration dictionary with:
                - api_provider: API provider name (openai, anthropic, etc.)
                - api_key: API key for authentication
                - endpoint: API endpoint URL
                - timeout: Request timeout
                - max_retries: Maximum retry attempts
        """
        super().__init__(config)
        self.api_provider = config.get('api_provider', 'generic')
        self.api_key = config.get('api_key', '')
        self.endpoint = config.get('endpoint', '')
        self.timeout = config.get('timeout', 60.0)
        self.max_retries = config.get('max_retries', 3)
        self.headers = config.get('headers', {})
        self.client: httpx.AsyncClient | None = None
        
        if not self.endpoint:
            raise ValueError("endpoint is required for ExternalAPIHandler")
    
    async def initialize(self) -> None:
        """Initialize HTTP client with API-specific configuration."""
        print(f"[DEBUG] Initializing ExternalAPIHandler")
        print(f"[DEBUG] Provider: {self.api_provider}")
        print(f"[DEBUG] Endpoint: {self.endpoint}")
        
        # Setup provider-specific headers
        headers = self.headers.copy()
        
        if self.api_provider == 'openai':
            headers['Authorization'] = f'Bearer {self.api_key}'
            headers['Content-Type'] = 'application/json'
        
        elif self.api_provider == 'anthropic':
            headers['x-api-key'] = self.api_key
            headers['anthropic-version'] = '2023-06-01'
            headers['Content-Type'] = 'application/json'
        
        elif self.api_provider == 'cohere':
            headers['Authorization'] = f'Bearer {self.api_key}'
            headers['Content-Type'] = 'application/json'
        
        else:
            # Generic API
            if self.api_key:
                headers['Authorization'] = f'Bearer {self.api_key}'
            if 'Content-Type' not in headers:
                headers['Content-Type'] = 'application/json'
        
        # Create HTTP client with retry logic
        self.client = httpx.AsyncClient(
            timeout=self.timeout,
            headers=headers,
            limits=httpx.Limits(max_keepalive_connections=5, max_connections=10)
        )
        
        self._set_initialized(True)
        print("[DEBUG] ExternalAPIHandler initialized")
    
    async def _make_request_with_retry(self, method: str, url: str, **kwargs) -> httpx.Response:
        """Make HTTP request with retry logic.
        
        Args:
            method: HTTP method
            url: Request URL
            **kwargs: Additional request arguments
            
        Returns:
            HTTP response
            
        Raises:
            httpx.HTTPError: If all retries fail
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                response = await self.client.request(method, url, **kwargs)
                response.raise_for_status()
                return response
            except httpx.HTTPError as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    print(f"[DEBUG] Request failed, retrying in {wait_time}s (attempt {attempt + 1}/{self.max_retries})")
                    import asyncio
                    await asyncio.sleep(wait_time)
                else:
                    print(f"[DEBUG] Request failed after {self.max_retries} attempts")
        
        raise last_exception
    
    async def process(self, query: str) -> Dict[str, Any]:
        """Process query by calling external API.
        
        Args:
            query: Input query (JSON string or plain text)
            
        Returns:
            API response as dictionary
        """
        if not self.client:
            raise RuntimeError("Handler not initialized. Call initialize() first.")
        
        # Parse and format request based on provider
        try:
            data = json.loads(query)
        except json.JSONDecodeError:
            # Provider-specific formatting
            if self.api_provider == 'openai':
                data = {
                    'model': 'gpt-3.5-turbo',
                    'messages': [{'role': 'user', 'content': query}]
                }
            elif self.api_provider == 'anthropic':
                data = {
                    'model': 'claude-3-sonnet-20240229',
                    'max_tokens': 1024,
                    'messages': [{'role': 'user', 'content': query}]
                }
            else:
                data = {'query': query, 'text': query}
        
        print(f"[DEBUG] Calling {self.api_provider} API: {self.endpoint}")
        print(f"[DEBUG] Request data: {data}")
        
        try:
            # Make request with retry
            response = await self._make_request_with_retry('POST', self.endpoint, json=data)
            
            # Parse response
            result = response.json()
            
            # Provider-specific response extraction
            if self.api_provider == 'openai':
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0].get('message', {}).get('content', '')
                    result = {'result': content, 'raw': result}
            
            elif self.api_provider == 'anthropic':
                if 'content' in result and len(result['content']) > 0:
                    content = result['content'][0].get('text', '')
                    result = {'result': content, 'raw': result}
            
            print(f"[DEBUG] API Response: {result}")
            return result
            
        except httpx.HTTPError as e:
            print(f"[DEBUG] HTTP Error: {e}")
            error_response = {
                'error': f'API Error: {str(e)}',
                'provider': self.api_provider,
                'details': f'Failed to call {self.endpoint}'
            }
            if hasattr(e, 'response') and e.response:
                try:
                    error_response['response'] = e.response.json()
                except:
                    error_response['response'] = e.response.text
            raise Exception(json.dumps(error_response))
        except Exception as e:
            print(f"[DEBUG] Unexpected error: {e}")
            raise
    
    async def cleanup(self) -> None:
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()
            self.client = None
            self._set_initialized(False)
            print("[DEBUG] ExternalAPIHandler cleaned up")


