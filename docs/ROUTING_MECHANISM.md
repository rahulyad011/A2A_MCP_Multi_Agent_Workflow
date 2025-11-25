# Query Routing Mechanism Documentation

This document explains how queries flow from the Streamlit UI through the orchestrator agent to specialized agents in the Multi-Agent A2A system.

## Table of Contents

1. [Overview](#overview)
2. [Architecture Flow](#architecture-flow)
3. [Detailed Routing Process](#detailed-routing-process)
4. [Agent Discovery](#agent-discovery)
5. [LLM-Based Routing](#llm-based-routing)
6. [A2A Protocol Communication](#a2a-protocol-communication)
7. [Response Streaming](#response-streaming)
8. [Example Flows](#example-flows)

---

## Overview

The Multi-Agent A2A system uses an **intelligent orchestrator** that acts as a central router. When a user submits a query in Streamlit, the orchestrator:

1. **Discovers** available specialized agents via A2A protocol
2. **Analyzes** the query using an LLM to determine the best agent
3. **Routes** the query to the selected agent via A2A protocol
4. **Streams** the response back to the user through Streamlit

The system supports three types of agents:
- **Simple RAG Agent** (Port 10002): Document search and retrieval
- **Image Captioning Agent** (Port 10004): Image analysis and captioning
- **Iris Classifier Agent** (Port 10005): Machine learning classification

---

## Architecture Flow

```
┌─────────────┐
│  Streamlit  │
│     UI      │
└──────┬──────┘
       │ HTTP/A2A Protocol
       │ (Query + Optional Image)
       ▼
┌─────────────────────┐
│  Orchestrator Agent │
│    (Port 10003)     │
│                     │
│  1. Agent Discovery │
│  2. LLM Routing     │
│  3. A2A Forwarding  │
└──────┬──────────────┘
       │
       │ A2A Protocol
       │ (Message with Parts)
       ▼
┌─────────────────────────────────┐
│   Specialized Agent (Selected)  │
│                                 │
│  • RAG Agent (10002)            │
│  • Image Agent (10004)          │
│  • Iris Agent (10005)           │
└──────┬──────────────────────────┘
       │
       │ A2A Protocol
       │ (Streaming Response)
       ▼
┌─────────────────────┐
│  Orchestrator Agent │
│  (LLM Summarization)│
└──────┬──────────────┘
       │
       │ HTTP/A2A Protocol
       │ (Streaming Response)
       ▼
┌─────────────┐
│  Streamlit  │
│     UI      │
└─────────────┘
```

---

## Detailed Routing Process

### Step 1: User Query Submission (Streamlit → Orchestrator)

**Location**: `app.py` - `send_query()` function

When a user submits a query in Streamlit:

```python
# User types query or clicks example query
query = st.chat_input("Type your message here...")

# If image is uploaded, it's included
image = st.session_state.get('uploaded_image', None)

# Query is sent to orchestrator via A2A client
response = run_async(send_query(query, image=image))
```

**What happens**:
1. Streamlit creates an A2A `Message` with:
   - Text part containing the query
   - Optional `DataPart` if an image is uploaded (base64 encoded)
2. Message is sent via `A2AClient.send_message_streaming()` to orchestrator (http://localhost:10003)
3. The orchestrator receives the message through the A2A server

---

### Step 2: Orchestrator Receives Query

**Location**: `src/agents/orchestrator/executor_host.py` - `execute()` method

```python
async def execute(self, context: RequestContext, event_queue: EventQueue):
    query = context.get_user_input()
    original_message = context.message  # Preserves images, etc.
    
    # Route query using host orchestrator
    async for event in self.host.route_query(query, original_message=original_message):
        # Stream response back to Streamlit
        await event_queue.enqueue_event(event)
```

**What happens**:
1. The A2A server extracts the user query from the message
2. The original message (with all parts) is preserved for forwarding
3. `HostOrchestrator.route_query()` is called to determine routing

---

### Step 3: Agent Discovery (Lazy Initialization)

**Location**: `src/agents/orchestrator/agent_host.py` - `ensure_agents_initialized()`

```python
async def ensure_agents_initialized(self):
    if self._agents_initialized:
        return
    
    # Fetch agent cards from all remote agents
    for url in self.remote_agent_urls:
        card = await A2ACardResolver.get_agent_card(url)
        self.register_agent_card(card)
```

**What happens**:
1. On first query, orchestrator discovers available agents
2. For each URL in `config/orchestrator.yaml`:
   - `http://localhost:10002` (RAG Agent)
   - `http://localhost:10004` (Image Agent)
   - `http://localhost:10005` (Iris Agent)
3. Orchestrator fetches each agent's `AgentCard` via A2A protocol
4. Agent cards contain:
   - Agent name and description
   - Available skills
   - Capabilities (streaming, input/output modes)
5. Each agent is registered in `self.remote_agent_connections` dictionary

**Agent Card Example**:
```json
{
  "name": "Simple RAG Agent",
  "description": "Document search using ChromaDB",
  "skills": [
    {
      "id": "document_search",
      "description": "Search documents using vector similarity"
    }
  ],
  "capabilities": {
    "streaming": true
  }
}
```

---

### Step 4: LLM-Based Routing Decision

**Location**: `src/agents/orchestrator/agent_host.py` - `route_query()` method

The orchestrator uses an LLM to intelligently route queries:

#### 4.1: Special Case Detection (Iris Classification)

```python
# Fast-path for iris classification queries
if self._is_iris_classification_query(query):
    # Route directly to Iris Classifier Agent
    async for chunk in self._send_to_agent(iris_agent_name, query, original_message):
        yield chunk
    return
```

**Detection Logic**:
- Checks if query contains iris feature names: `sepal_length`, `sepal_width`, `petal_length`, `petal_width`
- Checks if query is JSON with numeric values matching iris features
- If detected, routes directly without LLM call (faster)

#### 4.2: LLM Routing Decision

```python
# Build system prompt with available agents
system_prompt = self.get_system_prompt()  # Includes agent descriptions

# Call LLM with query
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": query}
]

response = await self._call_llm(messages, temperature=0.3)
llm_response = response.choices[0].message.content

# Parse JSON response
decision = json.loads(llm_response)
agent_name = decision.get('agent')  # e.g., "Simple RAG Agent"
```

**System Prompt Structure**:
```
You are an expert orchestrator that intelligently routes user requests to specialized AI agents.

Available Agents:
- Simple RAG Agent: Document search using ChromaDB
  - Skill: Search documents using vector similarity
- Image Captioning Agent: BLIP model for image analysis
  - Skill: Generate descriptive captions
- Iris Classifier Agent: ML Pipeline Agent for Iris flower classification
  - Skill: Classify iris flowers using Random Forest

Guidelines:
- For questions about documents, programming, concepts → use "Simple RAG Agent"
- For image captioning or image analysis → use "Image Captioning Agent"
- For iris flower classification or queries with numeric features → use "Iris Classifier Agent"

Response Format:
{
    "agent": "agent_name_here",
    "reasoning": "brief explanation"
}
```

**LLM Response Example**:
```json
{
    "agent": "Simple RAG Agent",
    "reasoning": "User is asking about a programming concept, which requires document search"
}
```

---

### Step 5: Forward Query to Selected Agent

**Location**: `src/agents/orchestrator/agent_host.py` - `_send_to_agent()` method

```python
async def _send_to_agent(self, agent_name: str, query: str, original_message: Optional[Message]):
    # Get A2A client for the selected agent
    client = self.remote_agent_connections[agent_name]
    
    # Create or forward message
    if original_message and original_message.parts:
        # Forward all parts (preserves images, etc.)
        request_message = Message(
            role=Role.user,
            parts=original_message.parts,  # Includes text + image if present
            message_id=uuid.uuid4().hex,
        )
    else:
        # Create new message with just text
        request_message = Message(
            role=Role.user,
            parts=[Part(root=TextPart(text=query))],
            message_id=uuid.uuid4().hex,
        )
    
    # Send via A2A protocol and collect response
    async for event in client.agent_client.send_message(request_message):
        # Collect response chunks
        collected_response.append(text)
```

**What happens**:
1. Orchestrator retrieves the A2A client for the selected agent from `remote_agent_connections`
2. Creates or forwards the original `Message` with all parts:
   - **Text part**: The user query
   - **Data part**: Image (if uploaded) as base64-encoded PNG
3. Sends message via A2A protocol to the specialized agent
4. Collects streaming response from the agent

---

### Step 6: Specialized Agent Processing

Each specialized agent processes the query according to its capabilities:

#### RAG Agent (`src/agents/simple_rag/agent.py`)
- Extracts query text
- Performs vector similarity search in ChromaDB
- Returns relevant document chunks

#### Image Captioning Agent (`src/agents/image_caption/agent.py`)
- Extracts image from `DataPart`
- Processes image through BLIP model
- Generates descriptive caption

#### Iris Classifier Agent (`src/agents/external_agent/agents/iris_classifier/agent.py`)
- Parses query to extract feature values (JSON, list, or space-separated)
- Runs prediction through Random Forest model
- Returns classification result with probabilities

---

### Step 7: Response Collection and LLM Summarization

**Location**: `src/agents/orchestrator/agent_host.py` - `_send_to_agent()` and `_summarize_with_llm()`

```python
# Collect full response from agent
full_response = ''.join(collected_response)

# Use LLM to summarize/improve response
async for chunk in self._summarize_with_llm(query, full_response, agent_name):
    yield chunk
```

**LLM Summarization**:
The orchestrator uses an LLM to improve the agent's response:

```python
system_prompt = """You are an intelligent assistant that helps present information 
from specialized agents in a clear and concise way.

Your task:
1. Read the agent's response carefully
2. Present the key information in a well-formatted, easy-to-read manner
3. Maintain accuracy - don't add information not in the agent's response
4. Make the response conversational and helpful
"""

user_prompt = f"""User Query: {query}

Agent Response from {agent_name}:
{agent_response}

Please provide a clear, well-formatted summary of this information."""
```

**Why Summarization?**
- Agents may return raw data (e.g., document chunks, classification probabilities)
- LLM formats the response in a user-friendly way
- Ensures consistent presentation across different agent types

---

### Step 8: Stream Response Back to Streamlit

**Location**: `src/agents/orchestrator/executor_host.py` - `execute()` method

```python
async for event in self.host.route_query(query, original_message=original_message):
    # Create A2A event
    message = TaskArtifactUpdateEvent(
        context_id=context.context_id,
        task_id=context.task_id,
        artifact=new_text_artifact(
            name='orchestrator_result',
            text=event['content'],
        ),
    )
    # Stream to client (Streamlit)
    await event_queue.enqueue_event(message)
```

**What happens**:
1. Orchestrator yields response chunks from LLM summarization
2. Each chunk is wrapped in an A2A `TaskArtifactUpdateEvent`
3. Events are enqueued and sent to Streamlit via A2A protocol
4. Streamlit receives streaming chunks and displays them in real-time

**In Streamlit** (`app.py`):
```python
async for chunk in stream_response:
    text = get_response_text(chunk)  # Extract text from A2A chunk
    if text:
        full_response += text
        # Display incrementally in UI
```

---

## Agent Discovery

### Configuration

Agents are configured in `config/orchestrator.yaml`:

```yaml
orchestrator:
  remote_agent_urls:
    - "http://localhost:10002"  # Simple RAG Agent
    - "http://localhost:10004"  # Image Caption Agent
    - "http://localhost:10005"  # Iris Classifier Agent
```

### Discovery Process

1. **Lazy Initialization**: Agents are discovered on the first query (not at startup)
2. **Parallel Discovery**: All agent cards are fetched concurrently using `asyncio.gather()`
3. **Error Handling**: If one agent fails to respond, others are still discovered
4. **Caching**: Agent cards are cached in `self.cards` dictionary after first discovery

### Agent Card Registration

```python
def register_agent_card(self, card: AgentCard):
    # Create A2A client connection
    remote_connection = RemoteAgentConnection(self.client_factory, card)
    self.remote_agent_connections[card.name] = remote_connection
    self.cards[card.name] = card
    
    # Build agents info string for LLM prompt
    self.agents_info = '\n'.join([json.dumps(info, indent=2) for info in agent_info])
```

---

## LLM-Based Routing

### LLM Configuration

The orchestrator supports two LLM backends:

1. **LiteLLM** (default): Uses `gemini/gemini-2.0-flash-001` or custom model
2. **OCI GenAI**: Oracle Cloud Infrastructure Generative AI service

**Configuration** (`config/orchestrator.yaml`):
```yaml
llm:
  model_name: "${LITELLM_MODEL:gemini/gemini-2.0-flash-001}"
  oci:
    enabled: false
    model_id: "${OCI_MODEL_ID:cohere.command-r-plus}"
    endpoint: "${OCI_GENAI_ENDPOINT:}"
```

### Routing Temperature

- **Routing Decision**: `temperature=0.3` (more deterministic, consistent routing)
- **Response Summarization**: `temperature=0.7` (more creative, natural language)

### Routing Guidelines

The system prompt includes specific guidelines:

```python
guidelines = []
if "Simple RAG Agent" in agent_names:
    guidelines.append("- For questions about documents, programming, concepts → use \"Simple RAG Agent\"")
if "Image Captioning Agent" in agent_names:
    guidelines.append("- For image captioning or image analysis → use \"Image Captioning Agent\"")
if "Iris Classifier Agent" in agent_names:
    guidelines.append("- For iris flower classification, ML predictions, or queries with numeric features → use \"Iris Classifier Agent\"")
```

---

## A2A Protocol Communication

### Message Structure

A2A messages use a structured format:

```python
Message(
    role=Role.user,
    parts=[
        Part(root=TextPart(text="What is Python?")),
        Part(root=DataPart(data={
            "mime_type": "image/png",
            "data": "base64_encoded_image_data"
        }))
    ],
    message_id="unique_message_id"
)
```

### Transport Protocols

The orchestrator supports:
- **JSON-RPC**: Primary protocol for A2A communication
- **HTTP JSON**: Fallback protocol

**Configuration**:
```python
config = ClientConfig(
    httpx_client=self.httpx_client,
    supported_transports=[
        TransportProtocol.jsonrpc,
        TransportProtocol.http_json,
    ],
)
```

### Remote Agent Connection

```python
class RemoteAgentConnection:
    def __init__(self, client_factory: ClientFactory, agent_card: AgentCard):
        self.agent_client: Client = client_factory.create(agent_card)
        self.card: AgentCard = agent_card
```

The `RemoteAgentConnection` manages:
- A2A client for the remote agent
- Agent card metadata
- Message sending and response collection

---

## Response Streaming

### Streaming Architecture

The system uses **async generators** for streaming:

```python
async def route_query(self, query: str, original_message: Optional[Message] = None):
    # ... routing logic ...
    async for chunk in self._send_to_agent(agent_name, query, original_message):
        yield chunk  # Stream chunks as they arrive
```

### Chunk Format

```python
{
    'content': 'Response text chunk',
    'done': False  # True when complete
}
```

### Streamlit Integration

```python
async for chunk in stream_response:
    text = get_response_text(chunk)
    if text:
        full_response += text
        # UI updates incrementally
```

### Benefits

1. **Real-time Feedback**: Users see responses as they're generated
2. **Lower Latency**: First chunk appears quickly
3. **Better UX**: Progressive rendering in Streamlit chat interface

---

## Example Flows

### Example 1: Document Query

**User Query**: "What is Python?"

1. **Streamlit** → Sends query to orchestrator
2. **Orchestrator** → LLM analyzes: "Document question → RAG Agent"
3. **RAG Agent** → Searches ChromaDB, returns document chunks
4. **Orchestrator** → LLM summarizes response
5. **Streamlit** → Displays formatted answer

**Flow**:
```
Streamlit → Orchestrator → LLM Routing → RAG Agent → Orchestrator → LLM Summary → Streamlit
```

---

### Example 2: Image Analysis

**User Query**: "What is in this image?" (with uploaded image)

1. **Streamlit** → Sends query + base64 image to orchestrator
2. **Orchestrator** → LLM analyzes: "Image question → Image Captioning Agent"
3. **Orchestrator** → Forwards message with `DataPart` containing image
4. **Image Agent** → Processes image through BLIP, generates caption
5. **Orchestrator** → LLM formats caption nicely
6. **Streamlit** → Displays image description

**Flow**:
```
Streamlit → Orchestrator → LLM Routing → Image Agent → Orchestrator → LLM Summary → Streamlit
```

**Key Point**: The image is preserved through the entire chain via `original_message.parts`

---

### Example 3: Iris Classification

**User Query**: `{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}`

1. **Streamlit** → Sends JSON query to orchestrator
2. **Orchestrator** → Fast-path detection: "Contains iris features → Iris Agent"
3. **Iris Agent** → Parses JSON, runs Random Forest prediction
4. **Iris Agent** → Returns classification with probabilities
5. **Orchestrator** → LLM formats result nicely
6. **Streamlit** → Displays classification result

**Flow**:
```
Streamlit → Orchestrator → Fast-Path Detection → Iris Agent → Orchestrator → LLM Summary → Streamlit
```

**Key Point**: Iris queries bypass LLM routing for speed (direct pattern matching)

---

## Summary

The routing mechanism provides:

1. **Intelligent Routing**: LLM analyzes queries to select the best agent
2. **Flexible Discovery**: Agents are discovered dynamically via A2A protocol
3. **Preserved Context**: Images and other data parts are forwarded correctly
4. **Streaming Responses**: Real-time feedback through async generators
5. **Enhanced Output**: LLM summarization improves agent responses
6. **Protocol Compliance**: Full A2A protocol support for interoperability

This architecture enables a scalable, extensible multi-agent system where new agents can be added by simply updating the configuration file.

