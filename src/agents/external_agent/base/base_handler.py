"""Base handler interface for external agent handlers."""
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseHandler(ABC):
    """Abstract base class for agent handlers.
    
    Handlers implement the core logic for different agent types:
    - REST API calls
    - ML Model inference
    - Software Service integration
    - External API integration
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the handler with configuration.
        
        Args:
            config: Handler-specific configuration dictionary
        """
        self.config = config
        self._initialized = False
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the handler (load models, connect to services, etc.).
        
        This is called after __init__ to perform async initialization.
        """
        pass
    
    @abstractmethod
    async def process(self, query: str) -> Dict[str, Any]:
        """Process a query and return the response.
        
        Args:
            query: Input query string
            
        Returns:
            Dictionary with the response data
            
        Raises:
            Exception: If processing fails
        """
        pass
    
    @abstractmethod
    async def cleanup(self) -> None:
        """Cleanup resources (close connections, etc.)."""
        pass
    
    def is_initialized(self) -> bool:
        """Check if handler is initialized.
        
        Returns:
            True if initialized, False otherwise
        """
        return self._initialized
    
    def _set_initialized(self, value: bool = True) -> None:
        """Set initialization status.
        
        Args:
            value: Initialization status
        """
        self._initialized = value


