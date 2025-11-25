"""Configuration validator for external agents."""
from typing import Any, Dict, List


class ConfigValidator:
    """Validator for external agent configurations."""
    
    REQUIRED_AGENT_FIELDS = ['name', 'description', 'version', 'port', 'url']
    REQUIRED_AGENT_CONFIG_FIELDS = ['agent_type']
    SUPPORTED_AGENT_TYPES = ['rest_api', 'ml_model', 'software_service', 'external_api']
    
    @classmethod
    def validate(cls, config: Dict[str, Any]) -> tuple[bool, List[str]]:
        """Validate agent configuration.
        
        Args:
            config: Configuration dictionary to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check top-level structure
        if 'agent' not in config:
            errors.append("Missing 'agent' key in configuration")
            return False, errors
        
        agent_config = config['agent']
        
        # Check required fields
        for field in cls.REQUIRED_AGENT_FIELDS:
            if field not in agent_config:
                errors.append(f"Missing required field: agent.{field}")
        
        # Check agent_config section
        if 'agent_config' not in agent_config:
            errors.append("Missing 'agent_config' section")
        else:
            agent_config_section = agent_config['agent_config']
            
            # Check agent_type
            if 'agent_type' not in agent_config_section:
                errors.append("Missing 'agent_config.agent_type'")
            else:
                agent_type = agent_config_section['agent_type']
                if agent_type not in cls.SUPPORTED_AGENT_TYPES:
                    errors.append(
                        f"Unsupported agent_type: {agent_type}. "
                        f"Supported: {cls.SUPPORTED_AGENT_TYPES}"
                    )
                
                # Validate type-specific config
                handler_config = agent_config_section.get('handler_config', {})
                type_errors = cls._validate_handler_config(agent_type, handler_config)
                errors.extend(type_errors)
        
        return len(errors) == 0, errors
    
    @classmethod
    def _validate_handler_config(cls, agent_type: str, handler_config: Dict[str, Any]) -> List[str]:
        """Validate handler-specific configuration.
        
        Args:
            agent_type: Type of agent
            handler_config: Handler configuration dictionary
            
        Returns:
            List of validation errors
        """
        errors = []
        
        if agent_type == 'rest_api':
            if 'api_url' not in handler_config:
                errors.append("rest_api handler requires 'handler_config.api_url'")
        
        elif agent_type == 'ml_model':
            if 'model_path' not in handler_config:
                errors.append("ml_model handler requires 'handler_config.model_path'")
        
        elif agent_type == 'software_service':
            if 'connection_string' not in handler_config:
                errors.append("software_service handler requires 'handler_config.connection_string'")
        
        elif agent_type == 'external_api':
            if 'endpoint' not in handler_config:
                errors.append("external_api handler requires 'handler_config.endpoint'")
        
        return errors


