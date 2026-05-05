#!/bin/bash
# Script to create a new external agent from template

set -e

if [ $# -lt 1 ]; then
    echo "Usage: $0 <agent_name> [agent_type]"
    echo ""
    echo "Creates a new external agent from template."
    echo ""
    echo "Arguments:"
    echo "  agent_name   Name of the new agent (e.g., my_api_agent)"
    echo "  agent_type   Optional: rest_api, ml_model, software_service, external_api"
    echo ""
    echo "Example:"
    echo "  $0 my_api_agent rest_api"
    exit 1
fi

AGENT_NAME=$1
AGENT_TYPE=${2:-rest_api}

# Paths
TEMPLATE_DIR="src/agents/external_agent/templates/agent_template"
AGENT_DIR="src/agents/external_agent/agents/${AGENT_NAME}"
CONFIG_DIR="config/agents"
EXAMPLE_CONFIG="config/agents/rest_api_example.yaml"

# Check if agent already exists
if [ -d "$AGENT_DIR" ]; then
    echo "Error: Agent directory already exists: $AGENT_DIR"
    exit 1
fi

echo "Creating external agent: $AGENT_NAME"
echo "Agent type: $AGENT_TYPE"
echo ""

# Create agent directory
echo "1. Creating agent directory..."
mkdir -p "$AGENT_DIR"

# Copy template files
echo "2. Copying template files..."
cp "$TEMPLATE_DIR/agent.py" "$AGENT_DIR/agent.py"
cp "$TEMPLATE_DIR/executor.py" "$AGENT_DIR/executor.py"
cp "$TEMPLATE_DIR/main.py" "$AGENT_DIR/main.py"
cp "$TEMPLATE_DIR/__init__.py" "$AGENT_DIR/__init__.py"

# Update agent name in files
echo "3. Updating agent name in files..."
sed -i.bak "s/your_agent_name/$AGENT_NAME/g" "$AGENT_DIR"/*.py
rm "$AGENT_DIR"/*.bak

# Update imports in executor.py
echo "4. Updating imports..."
sed -i.bak "s|from src.agents.external_agent.templates.agent_template.agent import create_agent|from src.agents.external_agent.agents.${AGENT_NAME}.agent import create_agent|g" "$AGENT_DIR/executor.py" 2>/dev/null || true
sed -i.bak "s|# from src.agents.external_agent.agents.your_agent_name.executor import ExternalAgentExecutor|from src.agents.external_agent.agents.${AGENT_NAME}.executor import ExternalAgentExecutor|g" "$AGENT_DIR/main.py" 2>/dev/null || true
rm "$AGENT_DIR"/*.bak 2>/dev/null || true

# Create configuration file
echo "5. Creating configuration file..."
if [ -f "$EXAMPLE_CONFIG" ]; then
    cp "$EXAMPLE_CONFIG" "$CONFIG_DIR/${AGENT_NAME}.yaml"
    
    # Update config with agent name and type
    sed -i.bak "s/rest_api_example/$AGENT_NAME/g" "$CONFIG_DIR/${AGENT_NAME}.yaml"
    sed -i.bak "s/REST API Example Agent/${AGENT_NAME^} Agent/g" "$CONFIG_DIR/${AGENT_NAME}.yaml"
    sed -i.bak "s/agent_type: \"rest_api\"/agent_type: \"$AGENT_TYPE\"/g" "$CONFIG_DIR/${AGENT_NAME}.yaml"
    sed -i.bak "s/10008/1001$(echo $AGENT_NAME | md5sum | head -c 1)/g" "$CONFIG_DIR/${AGENT_NAME}.yaml" 2>/dev/null || true
    rm "$CONFIG_DIR/${AGENT_NAME}.yaml.bak" 2>/dev/null || true
else
    echo "Warning: Example config not found, creating basic config..."
    cat > "$CONFIG_DIR/${AGENT_NAME}.yaml" <<EOF
agent:
  name: "${AGENT_NAME^} Agent"
  description: "External agent: $AGENT_NAME"
  version: "1.0.0"
  port: 10010
  url: "http://localhost:10010"
  
  capabilities:
    streaming: true
    input_modes: ["text"]
    output_modes: ["text"]
  
  skills:
    - id: "default_skill"
      name: "Default Skill"
      description: "Agent skill"
      tags: ["external"]
      examples:
        - "Example query"
  
  agent_config:
    agent_type: "$AGENT_TYPE"
    handler_config:
      # Add handler-specific configuration here
EOF
fi

echo ""
echo "✅ Agent created successfully!"
echo ""
echo "Next steps:"
echo "1. Edit config file: $CONFIG_DIR/${AGENT_NAME}.yaml"
echo "2. Configure handler_config for your agent type: $AGENT_TYPE"
echo "3. Run the agent: python $AGENT_DIR/main.py"
echo ""
echo "To add to orchestrator, add this URL to config/orchestrator.yaml:"
echo "  - \"http://localhost:$(grep 'port:' "$CONFIG_DIR/${AGENT_NAME}.yaml" | head -1 | awk '{print $2}')\""


