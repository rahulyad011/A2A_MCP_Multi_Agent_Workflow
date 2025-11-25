# External Agent Framework - Complete Guide

## Overview

The External Agent Framework is a plug-and-play system for creating external agents that can be easily configured, extended, and deployed. It supports multiple agent types (REST API, ML Model, Software Service, External API) with shared boilerplate code to minimize duplication.

### Key Features

- **Plug-and-Play**: Create new agents by copying a template and editing YAML configuration
- **Configurable**: Change agent type, skills, and capabilities via configuration files
- **Shared Boilerplate**: Common logic in base classes reduces code duplication
- **Type Flexibility**: Switch between REST API, ML Model, Software Service, and External API via config
- **Extensible**: Easy to add new handler types
- **Orchestrator Compatible**: Works seamlessly with existing orchestrator via A2A protocol

---

## Architecture

### Directory Structure

```
src/agents/external_agent/
├── base/                    # Base classes
│   ├── base_handler.py      # Abstract handler interface
│   ├── base_agent.py        # Common agent functionality
│   └── base_executor.py     # A2A protocol integration
├── handlers/                # Handler implementations
│   ├── rest_api_handler.py
│   ├── ml_model_handler.py
│   ├── software_service_handler.py
│   └── external_api_handler.py
├── agents/                  # Agent instances
│   ├── rest_api_example/    # Example implementations
│   └── ml_model_example/
├── templates/               # Agent template
│   └── agent_template/
└── utils/                   # Utilities
    ├── agent_factory.py      # Creates agents from config
    └── config_validator.py   # Validates configurations
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Orchestrator                          │
│              (Discovers via A2A)                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              External Agent Instance                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   main.py    │→ │  executor.py│→ │   agent.py   │ │
│  │  (Server)    │  │  (A2A)      │  │  (Wrapper)   │ │
│  └──────────────┘  └──────────────┘  └──────┬───────┘ │
└───────────────────────────────────────────────┼─────────┘
                                                │
                                                ▼
┌─────────────────────────────────────────────────────────┐
│              BaseExternalAgent                           │
│  • Input/Output Transformation                          │
│  • Error Handling                                       │
│  • Response Streaming                                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Handler (Type-Specific)                     │
│  • REST API Handler                                     │
│  • ML Model Handler                                     │
│  • Software Service Handler                             │
│  • External API Handler                                 │
└─────────────────────────────────────────────────────────┘
```

---

## Code Flow

### Request Flow

1. **Orchestrator** receives user query and routes to appropriate agent via A2A protocol
2. **main.py** receives A2A request via `A2AStarletteApplication`
3. **executor.py** (`BaseExternalAgentExecutor`) extracts query from context
4. **agent.py** (`BaseExternalAgent`) transforms input and calls handler
5. **handler** (e.g., `RestAPIHandler`) processes the request
6. **agent.py** transforms output and streams response
7. **executor.py** sends response chunks via A2A event queue
8. **Orchestrator** receives and presents response to user

### Initialization Flow

```
1. main.py starts
   ↓
2. Loads config from YAML
   ↓
3. Creates AgentCard from config
   ↓
4. Creates Executor instance
   ↓
5. Executor creates Agent via Factory
   ↓
6. Factory creates Handler based on agent_type
   ↓
7. Handler initializes (loads model, connects to service, etc.)
   ↓
8. Agent wraps Handler in BaseExternalAgent
   ↓
9. Server starts and registers with A2A
```

### Component Responsibilities

#### Base Handler (`base/base_handler.py`)
- Abstract interface for all handlers
- Defines: `initialize()`, `process()`, `cleanup()`
- Tracks initialization state

#### Base Agent (`base/base_agent.py`)
- Wraps handler with common functionality
- Handles input/output transformation
- Manages error handling and logging
- Implements `stream_response()` for A2A protocol

#### Base Executor (`base/base_executor.py`)
- Bridges A2A protocol with agent
- Extracts user input from A2A context
- Streams responses via event queue
- Manages task lifecycle

#### Agent Factory (`utils/agent_factory.py`)
- Creates handler instances based on `agent_type`
- Wraps handler in `BaseExternalAgent`
- Maps agent types to handler classes

---

> **Note**: For usage instructions on creating and running agents, see the [README.md](../src/agents/external_agent/README.md). This document focuses on understanding the framework architecture and internals.

---

## Configuration Reference

### Complete Configuration Schema

```yaml
agent:
  name: "My External Agent"
  description: "Description of the agent"
  version: "1.0.0"
  port: 10010
  url: "http://localhost:10010"
  
  capabilities:
    streaming: true
    input_modes: ["text"]
    output_modes: ["text"]
  
  skills:
    - id: "skill_id"
      name: "Skill Name"
      description: "Skill description"
      tags: ["tag1", "tag2"]
      examples:
        - "Example query 1"
        - "Example query 2"
  
  agent_config:
    # Agent type: rest_api, ml_model, software_service, external_api
    agent_type: "rest_api"
    
    # Type-specific handler configuration
    handler_config:
      # Configuration varies by agent_type (see below)
    
    # Input/Output transformation
    input_transformation:
      type: "auto"  # auto, json, text, custom, none
    
    output_transformation:
      type: "auto"  # auto, format, json, custom, none
      format_template: "**Result:** {result}\n**Confidence:** {confidence:.2%}"
```

### Agent Type Configurations

#### 1. REST API Agent (`rest_api`)

Calls REST API endpoints with support for GET, POST, PUT, DELETE methods, authentication, and custom headers.

```yaml
agent_config:
  agent_type: "rest_api"
  handler_config:
    api_url: "http://localhost:8000/api/predict"
    method: "POST"  # GET, POST, PUT, DELETE
    timeout: 30.0
    headers:
      Content-Type: "application/json"
    auth:
      type: "bearer"  # bearer, basic, api_key, none
      token: "${API_TOKEN}"
      # For basic auth:
      # username: "${API_USERNAME}"
      # password: "${API_PASSWORD}"
      # For API key:
      # header_name: "X-API-Key"
```

#### 2. ML Model Agent (`ml_model`)

Runs ML model inference with support for scikit-learn, PyTorch, TensorFlow, and ONNX models.

```yaml
agent_config:
  agent_type: "ml_model"
  handler_config:
    model_path: "./models/model.pkl"
    model_type: "sklearn"  # sklearn, pytorch, tensorflow, onnx
    preprocess: "auto"  # auto, custom, none
```

#### 3. Software Service Agent (`software_service`)

Integrates with databases, message queues, and cache services.

```yaml
agent_config:
  agent_type: "software_service"
  handler_config:
    service_type: "database"  # database, queue, cache
    connection_string: "${DB_CONNECTION_STRING}"
    # Examples:
    # PostgreSQL: "postgresql://user:pass@localhost/db"
    # SQLite: "sqlite:///path/to/db.db"
    # Redis: "redis://localhost:6379"
```

#### 4. External API Agent (`external_api`)

Integrates with third-party APIs (OpenAI, Anthropic, Cohere, etc.) with retry logic and rate limiting.

```yaml
agent_config:
  agent_type: "external_api"
  handler_config:
    api_provider: "openai"  # openai, anthropic, cohere, generic
    api_key: "${OPENAI_API_KEY}"
    endpoint: "https://api.openai.com/v1/chat/completions"
    max_retries: 3
    timeout: 60.0
```

### Input/Output Transformation

The framework supports flexible input/output transformation:

```yaml
input_transformation:
  type: "auto"  # Options: auto, json, text, custom, none

output_transformation:
  type: "auto"  # Options: auto, format, json, custom, none
  format_template: "**Result:** {result}\n**Confidence:** {confidence:.2%}"
```

**Transformation Types:**
- `auto`: Automatically detects format (JSON, numeric arrays, plain text)
- `json`: Parses input as JSON or formats output as JSON
- `text`: Treats input/output as plain text
- `format`: Uses template string for output formatting
- `custom`: Uses custom transformation methods (requires subclassing)
- `none`: No transformation

---

## Advanced Usage

### Custom Input/Output Transformation

Override transformation methods in a custom agent class:

```python
from src.agents.external_agent.base.base_agent import BaseExternalAgent
from typing import Any, Dict

class CustomAgent(BaseExternalAgent):
    def _custom_input_transform(self, query: str) -> Any:
        # Your custom input transformation logic
        # e.g., parse special format, extract features, etc.
        return transformed_input
    
    def _custom_output_transform(self, response: Dict[str, Any]) -> str:
        # Your custom output formatting
        # e.g., format for specific display, add metadata, etc.
        return formatted_output
```

### Creating Custom Handlers

To add a new handler type:

1. **Create handler class** inheriting from `BaseHandler`:
   ```python
   from src.agents.external_agent.base.base_handler import BaseHandler
   
   class MyCustomHandler(BaseHandler):
       async def initialize(self) -> None:
           # Initialize your handler (load resources, connect, etc.)
           pass
       
       async def process(self, query: str) -> Dict[str, Any]:
           # Process query and return response
           return {'result': 'processed'}
       
       async def cleanup(self) -> None:
           # Cleanup resources
           pass
   ```

2. **Register in AgentFactory**:
   ```python
   # In utils/agent_factory.py
   HANDLER_MAP = {
       'rest_api': RestAPIHandler,
       'ml_model': MLModelHandler,
       'software_service': SoftwareServiceHandler,
       'external_api': ExternalAPIHandler,
       'my_custom': MyCustomHandler,  # Add your handler
   }
   ```

3. **Use in configuration**:
   ```yaml
   agent_config:
     agent_type: "my_custom"
     handler_config:
       # Your handler-specific config
   ```

---

## Integration Checklist

Use this checklist when creating a new external agent:

### Pre-Integration
- [ ] Python 3.8+ installed
- [ ] External service/API is accessible
- [ ] API credentials/keys available (if required)
- [ ] Understand API's input/output format

### Agent Creation
- [ ] Created agent using script or template
- [ ] Updated agent name in all files
- [ ] Created configuration file (`config/agents/my_agent.yaml`)
- [ ] Configured `agent_type` and `handler_config`
- [ ] Set port and URL
- [ ] Defined capabilities and skills

### Configuration
- [ ] Agent name, description, version set
- [ ] Port is unique and not in use
- [ ] Used environment variables for secrets (`${VAR_NAME}`)
- [ ] Input/output transformation configured
- [ ] Skills include examples for orchestrator routing

### Orchestrator Integration
- [ ] Added agent URL to `config/orchestrator.yaml`
- [ ] Agent URL matches port in agent config
- [ ] Orchestrator can discover agent

### Testing
- [ ] Agent starts without errors
- [ ] Agent responds to health check
- [ ] Agent processes test queries correctly
- [ ] Orchestrator discovers the agent
- [ ] Orchestrator routes queries to the agent
- [ ] Responses are formatted correctly
- [ ] Error handling works (service down, invalid input, etc.)

### Security
- [ ] API keys stored in environment variables
- [ ] No hardcoded secrets in code
- [ ] Proper authentication headers configured
- [ ] Input validation in place
- [ ] Error messages don't expose sensitive information

---

## Troubleshooting

### Agent Not Starting

**Symptoms:** Agent fails to start or crashes immediately

**Solutions:**
- Check that config file exists and is valid YAML
- Verify all required fields are present
- Check port is not already in use
- Review agent logs for specific errors
- Validate configuration using config validator

### Handler Initialization Fails

**Symptoms:** Agent starts but handler fails to initialize

**Solutions:**
- Verify `handler_config` matches the `agent_type`
- Check that required files exist (models, config files, etc.)
- Verify connection strings/URLs are correct
- Check that required dependencies are installed
- Review handler-specific requirements in documentation

### Agent Not Discovered by Orchestrator

**Symptoms:** Orchestrator doesn't find the agent

**Solutions:**
- Ensure agent is running and accessible
- Verify URL in orchestrator config matches agent URL exactly
- Check network connectivity between orchestrator and agent
- Verify agent responds to `/.well-known/agent.json`
- Check agent logs for registration errors
- Ensure agent port is not blocked by firewall

### Transformation Errors

**Symptoms:** Input/output format issues

**Solutions:**
- Check input/output format matches expectations
- Use `type: "auto"` for automatic detection
- Review transformation configuration
- Verify handler response format
- Check custom transformation logic if using `custom` type

### Performance Issues

**Symptoms:** Slow responses or timeouts

**Solutions:**
- Increase timeout values in handler config
- Check network latency to external services
- Review handler implementation for bottlenecks
- Consider caching for frequently accessed data
- Monitor resource usage (CPU, memory)

---

## Best Practices

### Configuration
1. **Use environment variables** for all sensitive data (API keys, tokens, passwords)
2. **Validate configuration** before deploying
3. **Use descriptive names** for agents and skills
4. **Document configuration options** in comments or README

### Development
1. **Test locally** before adding to orchestrator
2. **Use example agents** as reference implementations
3. **Follow the template structure** for consistency
4. **Add logging** for debugging and monitoring

### Security
1. **Never hardcode secrets** in configuration files
2. **Use proper authentication** methods (Bearer tokens, API keys)
3. **Validate input** to prevent injection attacks
4. **Sanitize error messages** to avoid exposing sensitive information

### Performance
1. **Set appropriate timeouts** for external calls
2. **Implement retry logic** for transient failures
3. **Use connection pooling** where applicable
4. **Monitor resource usage** and optimize as needed

### Maintenance
1. **Keep handlers updated** with latest dependencies
2. **Document custom transformations** in code comments
3. **Version your agents** in configuration
4. **Test after configuration changes**

---

## Examples

### Example Agents

The framework includes two complete example implementations:

1. **REST API Example** (`agents/rest_api_example/`)
   - Demonstrates REST API integration
   - Shows authentication configuration
   - Includes full configuration file

2. **ML Model Example** (`agents/ml_model_example/`)
   - Demonstrates ML model inference
   - Shows model loading and preprocessing
   - Includes full configuration file

### Reference Implementations

For more complex examples, see:
- `src/agents/external_api_agent/` - Original external API implementation
- `src/agents/external_agent/agents/iris_classifier/` - ML model implementation using framework

---

## Requirements

### Core Dependencies
- Python 3.8+
- httpx (for REST/External API handlers)
- numpy (for ML Model handler)

### Optional Dependencies

**For Software Service Handler:**
- asyncpg (PostgreSQL)
- aiomysql (MySQL)
- aiosqlite (SQLite)
- redis (Redis queue/cache)

**For ML Model Handler:**
- scikit-learn (sklearn models)
- torch (PyTorch models)
- tensorflow (TensorFlow models)
- onnxruntime (ONNX models)

---

## Support and Resources

### Documentation
- **Getting Started**: `src/agents/external_agent/README.md` - Usage instructions and quick start
- **Framework Reference**: This document - Architecture, code flow, and internals

### Code Resources
- **Template**: `src/agents/external_agent/templates/agent_template/` - Template for creating new agents
- **Examples**: `src/agents/external_agent/agents/` - Complete example implementations
- **Helper Script**: `scripts/create_external_agent.sh` - Automated agent creation

### Getting Help
- Review example implementations in `agents/`
- Check configuration files in `config/agents/`
- Review orchestrator integration in `config/orchestrator.yaml`
- See README.md for usage instructions and troubleshooting

