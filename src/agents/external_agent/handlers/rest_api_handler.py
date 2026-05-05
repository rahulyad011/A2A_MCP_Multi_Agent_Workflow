"""REST API handler for external agents."""
import json
from typing import Any, Dict

import httpx

from src.agents.external_agent.base.base_handler import BaseHandler


class RestAPIHandler(BaseHandler):
    """Handler for REST API endpoints.
    
    Supports:
    - GET, POST, PUT, DELETE methods
    - Authentication (Bearer, Basic, API Key)
    - Custom headers
    - Request/response transformation
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize REST API handler.
        
        Args:
            config: Configuration dictionary with:
                - api_url: API endpoint URL
                - method: HTTP method (default: POST)
                - headers: Custom headers
                - timeout: Request timeout (default: 30.0)
                - auth: Authentication config
        """
        super().__init__(config)
        self.api_url = config.get('api_url')
        self.method = config.get('method', 'POST').upper()
        self.timeout = config.get('timeout', 30.0)
        self.headers = config.get('headers', {})
        self.auth_config = config.get('auth', {})
        self.client: httpx.AsyncClient | None = None
        
        if not self.api_url:
            raise ValueError("api_url is required for RestAPIHandler")
    
    async def initialize(self) -> None:
        """Initialize HTTP client with authentication."""
        print(f"[DEBUG] Initializing RestAPIHandler for {self.api_url}")
        
        # Setup authentication
        headers = self.headers.copy()
        auth_type = self.auth_config.get('type', 'none')
        
        if auth_type == 'bearer':
            token = self.auth_config.get('token', '')
            if token:
                headers['Authorization'] = f'Bearer {token}'
        
        elif auth_type == 'basic':
            username = self.auth_config.get('username', '')
            password = self.auth_config.get('password', '')
            if username and password:
                import base64
                credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
                headers['Authorization'] = f'Basic {credentials}'
        
        elif auth_type == 'api_key':
            api_key = self.auth_config.get('api_key', '')
            header_name = self.auth_config.get('header_name', 'X-API-Key')
            if api_key:
                headers[header_name] = api_key
        
        # Create HTTP client
        self.client = httpx.AsyncClient(
            timeout=self.timeout,
            headers=headers
        )
        
        self._set_initialized(True)
        print(f"[DEBUG] RestAPIHandler initialized (method: {self.method})")
    
    async def process(self, query: str) -> Dict[str, Any]:
        """Process query by making HTTP request.
        
        Args:
            query: Input query (can be JSON string or plain text)
            
        Returns:
            API response as dictionary
            
        Raises:
            httpx.HTTPError: If API call fails
        """
        if not self.client:
            raise RuntimeError("Handler not initialized. Call initialize() first.")
        
        # Parse query (try JSON first)
        try:
            data = json.loads(query)
        except json.JSONDecodeError:
            data = {'query': query}
        
        print(f"[DEBUG] Calling {self.method} {self.api_url}")
        print(f"[DEBUG] Request data: {data}")
        
        try:
            # Make request based on method
            if self.method == 'GET':
                response = await self.client.get(self.api_url, params=data)
            elif self.method == 'POST':
                response = await self.client.post(self.api_url, json=data)
            elif self.method == 'PUT':
                response = await self.client.put(self.api_url, json=data)
            elif self.method == 'DELETE':
                response = await self.client.delete(self.api_url, params=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {self.method}")
            
            response.raise_for_status()
            
            # Try to parse JSON response
            try:
                result = response.json()
            except json.JSONDecodeError:
                result = {'result': response.text}
            
            print(f"[DEBUG] API Response: {result}")
            return result
            
        except httpx.HTTPError as e:
            print(f"[DEBUG] HTTP Error: {e}")
            error_response = {
                'error': f'HTTP Error: {str(e)}',
                'details': f'Failed to call {self.method} {self.api_url}'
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
            print("[DEBUG] RestAPIHandler cleaned up")


