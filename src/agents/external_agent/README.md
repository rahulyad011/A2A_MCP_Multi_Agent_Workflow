# External Agent Framework

A plug-and-play framework for creating external agents that can be easily configured, extended, and deployed. This framework supports multiple agent types (REST API, ML Model, Software Service, External API) with shared boilerplate code to minimize duplication.

## Features

- **Plug-and-Play**: Create new agents by copying a template and editing YAML configuration
- **Configurable**: Change agent type, skills, and capabilities via configuration files
- **Shared Boilerplate**: Common logic in base classes reduces code duplication
- **Type Flexibility**: Switch between REST API, ML Model, Software Service, and External API via config
- **Extensible**: Easy to add new handler types
- **Orchestrator Compatible**: Works seamlessly with existing orchestrator via A2A protocol

## Quick Start

### Creating a New Agent

#### Method 1: Using the Helper Script (Recommended)

```bash
./scripts/create_external_agent.sh my_agent rest_api
```

This automatically:
- Creates agent directory structure
- Copies template files
- Updates all references to your agent name
- Creates configuration file

#### Method 2: Manual Creation

1. **Copy the template:**
   ```bash
   cp -r src/agents/external_agent/templates/agent_template \
         src/agents/external_agent/agents/my_agent
   ```

2. **Update agent name in files:**
   - Replace `your_agent_name` with `my_agent` in all `.py` files
   - Update import paths in `executor.py` and `main.py`

3. **Create configuration:**
   ```bash
   cp config/agents/rest_api_example.yaml config/agents/my_agent.yaml
   ```
   Edit the config file with your settings

4. **Run the agent:**
   ```bash
   python src/agents/external_agent/agents/my_agent/main.py
   ```

### Adding Agent to Orchestrator

Add your agent's URL to `config/orchestrator.yaml`:

```yaml
remote_agent_urls:
  - "http://localhost:10002"  # Simple RAG Agent
  - "http://localhost:10004"  # Image Caption Agent
  - "http://localhost:10005"  # Iris Classifier Agent
  - "http://localhost:10010"  # Your new external agent
```

The orchestrator will automatically discover and route queries to your agent.

### Changing Agent Type

Simply update `agent_config.agent_type` in your YAML configuration:

```yaml
agent_config:
  agent_type: "ml_model"  # Change from rest_api to ml_model
  handler_config:
    # Update handler_config accordingly
    model_path: "./models/model.pkl"
    model_type: "sklearn"
```

### Modifying Skills and Capabilities

Update the `skills` and `capabilities` sections in your YAML:

```yaml
capabilities:
  streaming: true
  input_modes: ["text"]
  output_modes: ["text"]

skills:
  - id: "my_skill"
    name: "My Skill"
    description: "Description of what this skill does"
    tags: ["tag1", "tag2"]
    examples:
      - "Example query 1"
      - "Example query 2"
```

## Agent Types

The framework supports four agent types. See [Configuration Reference](#configuration-reference) for detailed configuration options.

### 1. REST API (`rest_api`)
Calls REST API endpoints with support for GET, POST, PUT, DELETE methods, authentication, and custom headers.

### 2. ML Model (`ml_model`)
Runs ML model inference with support for scikit-learn, PyTorch, TensorFlow, and ONNX models.

### 3. Software Service (`software_service`)
Integrates with databases (PostgreSQL, MySQL, SQLite), message queues (Redis), and cache services.

### 4. External API (`external_api`)
Integrates with third-party APIs (OpenAI, Anthropic, Cohere, etc.) with retry logic and rate limiting.

## Configuration Reference

### Basic Configuration Structure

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
    agent_type: "rest_api"  # rest_api, ml_model, software_service, external_api
    handler_config:
      # Type-specific configuration (see examples below)
    
    input_transformation:
      type: "auto"  # auto, json, text, custom, none
    
    output_transformation:
      type: "auto"  # auto, format, json, custom, none
```

### REST API Configuration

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
```

### ML Model Configuration

```yaml
agent_config:
  agent_type: "ml_model"
  handler_config:
    model_path: "./models/model.pkl"
    model_type: "sklearn"  # sklearn, pytorch, tensorflow, onnx
    preprocess: "auto"
```

### Software Service Configuration

```yaml
agent_config:
  agent_type: "software_service"
  handler_config:
    service_type: "database"  # database, queue, cache
    connection_string: "${DB_CONNECTION_STRING}"
```

### External API Configuration

```yaml
agent_config:
  agent_type: "external_api"
  handler_config:
    api_provider: "openai"  # openai, anthropic, cohere, generic
    api_key: "${OPENAI_API_KEY}"
    endpoint: "https://api.openai.com/v1/chat/completions"
    max_retries: 3
```

## Examples

The framework includes complete example implementations:

- **REST API Example**: `agents/rest_api_example/` - Demonstrates REST API integration
- **ML Model Example**: `agents/ml_model_example/` - Demonstrates ML model inference

Both examples include full implementation and configuration files.

## Integration Checklist

When creating a new agent, ensure:

- [ ] Agent created using script or template
- [ ] Configuration file created and validated
- [ ] Agent starts without errors
- [ ] Agent URL added to `config/orchestrator.yaml`
- [ ] Orchestrator discovers the agent
- [ ] Test queries work correctly

For a complete checklist, see the [Integration Checklist](#integration-checklist) in the framework documentation.

## Troubleshooting

### Agent Not Starting
- Check config file exists and is valid YAML
- Verify all required fields are present
- Check port is not already in use

### Handler Initialization Fails
- Verify `handler_config` matches the `agent_type`
- Check required files exist (models, config files, etc.)
- Verify connection strings/URLs are correct

### Agent Not Discovered by Orchestrator
- Ensure agent is running and accessible
- Verify URL in orchestrator config matches agent URL exactly
- Check network connectivity

For more detailed troubleshooting, see the [Troubleshooting Guide](docs/EXTERNAL_AGENT_FRAMEWORK.md#troubleshooting) in the framework documentation.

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

## Documentation

- **Getting Started**: This README
- **Framework Reference**: See `docs/EXTERNAL_AGENT_FRAMEWORK.md` for:
  - Architecture and code flow
  - Complete configuration reference
  - Advanced usage and customization
  - Detailed troubleshooting
  - Best practices

## Support

- Review example implementations in `agents/`
- Check configuration files in `config/agents/`
- See framework documentation: `docs/EXTERNAL_AGENT_FRAMEWORK.md`


