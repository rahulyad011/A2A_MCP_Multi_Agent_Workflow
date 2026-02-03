# Multi-Agent A2A Notebooks

Welcome to the Multi-Agent A2A interactive notebooks! This directory contains comprehensive Jupyter notebooks for understanding, testing, and experimenting with all backend components of the Multi-Agent A2A system.

## 📚 Available Notebooks

### `multi_agent_a2a_playground.ipynb`

A comprehensive, executable notebook that covers:

1. **System Architecture Overview** - Visual diagrams and component relationships
2. **Configuration System** - Loading and managing agent configurations
3. **Orchestrator Agent** - LLM-based intelligent routing mechanism
4. **RAG Agent** - Vector database and document retrieval
5. **Image Caption Agent** - BLIP model integration
6. **External Agent Framework** - Plug-and-play agent creation system
7. **Iris Classifier Agent** - ML model integration example
8. **A2A Protocol Deep Dive** - Agent-to-agent communication
9. **End-to-End Testing** - Complete system integration tests
10. **Creating Custom Agents** - Step-by-step guide with examples
11. **Troubleshooting & Best Practices** - Common issues and solutions

## 🚀 Getting Started

### Prerequisites

1. **Install Dependencies**:
   ```bash
   # From project root
   uv sync
   # or
   pip install -r requirements.txt
   ```

2. **Install Jupyter**:
   ```bash
   pip install jupyter notebook
   # or
   pip install jupyterlab
   ```

3. **Set Environment Variables**:
   ```bash
   export GOOGLE_API_KEY="your-google-api-key"
   # or
   export OPENAI_API_KEY="your-openai-api-key"
   ```

### Running the Notebook

1. **Navigate to notebooks directory**:
   ```bash
   cd notebooks
   ```

2. **Start Jupyter**:
   ```bash
   # Jupyter Notebook
   jupyter notebook
   
   # or Jupyter Lab (recommended)
   jupyter lab
   ```

3. **Open the notebook**:
   - Click on `multi_agent_a2a_playground.ipynb`
   - Run cells sequentially using `Shift + Enter`

### Running with Agents

For full end-to-end testing, start all agents first:

```bash
# From project root
bash scripts/start_agents.sh
```

This starts:
- RAG Agent (port 10002)
- Image Caption Agent (port 10004)
- Iris Classifier Agent (port 10005)
- Orchestrator Agent (port 10003)

## 📁 Directory Structure

```
notebooks/
├── multi_agent_a2a_playground.ipynb  # Main comprehensive notebook
├── data/                              # Sample data for testing
│   ├── sample_images/                 # Sample images for testing
│   │   └── image1.jpg                 # Example image
│   ├── sample_documents.json          # Sample documents for RAG
│   └── test_chroma_db/                # Test vector database (created on first run)
└── README.md                          # This file
```

## 🎯 What You'll Learn

### Core Concepts

- **Multi-Agent Architecture**: How agents communicate and collaborate
- **A2A Protocol**: Message structure, tasks, artifacts, and streaming
- **LLM-Based Routing**: Intelligent query analysis and agent selection
- **Vector Databases**: Document embeddings and similarity search
- **External Agent Framework**: Creating custom agents with minimal code

### Hands-On Skills

- Load and inspect agent configurations
- Test individual agent components
- Create and send A2A messages
- Build custom agents from scratch
- Debug agent communication issues
- Train and test ML models
- Perform document search and retrieval

## 📝 Notebook Sections Guide

### Section 1: System Architecture
- Visual architecture diagrams
- Component relationships
- Communication flow sequences
- **Time**: 5-10 minutes

### Section 2: Core Components (A-F)
- Configuration system walkthrough
- Orchestrator routing logic
- RAG agent document search
- Image caption generation
- External agent framework
- Iris classifier example
- **Time**: 30-45 minutes

### Section 3: A2A Protocol
- Message structure and types
- Agent cards and discovery
- Task and artifact system
- **Time**: 10-15 minutes

### Section 4: End-to-End Testing
- Agent status checks
- Direct agent communication
- Complete system flows
- **Time**: 15-20 minutes (requires running agents)

### Section 5: Creating Custom Agents
- Calculator agent example
- Handler implementation
- Configuration setup
- Testing and deployment
- **Time**: 20-30 minutes

### Section 6: Troubleshooting
- Common issues and solutions
- Debugging tools
- Best practices
- **Time**: 10-15 minutes

**Total Time**: 1.5 - 2.5 hours (depending on depth of exploration)

## 💡 Usage Tips

### Running Cells

- **Execute cell**: `Shift + Enter`
- **Execute and stay**: `Ctrl + Enter`
- **Insert cell below**: `B` (in command mode)
- **Delete cell**: `D, D` (press D twice in command mode)

### Best Practices

1. **Run cells in order**: The notebook is designed to be executed sequentially
2. **Read markdown cells**: They provide context and explanations
3. **Experiment**: Modify code cells to test different scenarios
4. **Save frequently**: Use `Ctrl + S` or `Cmd + S`
5. **Restart kernel if needed**: `Kernel > Restart & Clear Output`

### Working with Async Code

The notebook uses async/await for agent communication. Cells with async functions use:

```python
await some_async_function()
```

This works automatically in Jupyter notebooks with IPython 7.0+.

## 🔧 Troubleshooting

### Issue: Kernel Dies or Restarts

**Solution**: 
- Reduce memory usage by restarting kernel between large operations
- Close other applications
- Increase available RAM

### Issue: Import Errors

**Solution**:
```python
# Verify Python path
import sys
print(sys.path)

# Add project root if needed
sys.path.insert(0, '/path/to/project/root')
```

### Issue: Agents Not Responding

**Solution**:
1. Check if agents are running: `bash scripts/check_agents.sh`
2. Start agents: `bash scripts/start_agents.sh`
3. Check logs in `logs/` directory

### Issue: Model Not Found (Iris Classifier)

**Solution**:
```bash
# Train the model
python src/agents/external_agent/agents/iris_classifier/train.py
```

### Issue: ChromaDB Errors

**Solution**:
- Delete test database: `rm -rf notebooks/data/test_chroma_db`
- Restart kernel and re-run cells

## 📚 Additional Resources

### Documentation

- **Project README**: `../README.md` - Project overview and quick start
- **External Agent Framework**: `../docs/EXTERNAL_AGENT_FRAMEWORK.md` - Framework architecture
- **Routing Mechanism**: `../docs/ROUTING_MECHANISM.md` - Detailed routing explanation
- **External Agent Usage**: `../src/agents/external_agent/README.md` - Usage guide

### Code Examples

- **RAG Agent**: `../src/agents/simple_rag/`
- **Image Caption Agent**: `../src/agents/image_caption/`
- **Iris Classifier**: `../src/agents/external_agent/agents/iris_classifier/`
- **Orchestrator**: `../src/agents/orchestrator/`

### Scripts

- **Start Agents**: `../scripts/start_agents.sh`
- **Stop Agents**: `../scripts/stop_agents.sh`
- **Check Status**: `../scripts/check_agents.sh`

## 🎓 Learning Path

### Beginner

1. Read Section 1 (Architecture Overview)
2. Run Section 2A (Configuration System)
3. Explore Section 2C (RAG Agent)
4. Try Section 5 (Creating Custom Agents - Calculator example)

### Intermediate

1. Complete all of Section 2 (Core Components)
2. Study Section 3 (A2A Protocol)
3. Experiment with Section 4 (End-to-End Testing)
4. Create a custom agent in Section 5

### Advanced

1. Deep dive into orchestrator routing logic (Section 2B)
2. Implement custom transformations (Section 2E)
3. Build a production-ready custom agent (Section 5)
4. Optimize performance using Section 6 tips

## 🤝 Contributing

Found an issue or want to add more examples?

1. Create a new notebook or add cells to existing ones
2. Follow the existing structure and style
3. Add clear markdown explanations
4. Test all code cells before committing
5. Update this README if needed

## 📄 License

This notebook is part of the Multi-Agent A2A project. See the project's main LICENSE file for details.

## ❓ Questions?

- Review the documentation in `../docs/`
- Check the main project README
- Explore the code examples in the notebook
- Examine the source code in `../src/`

---

**Happy Learning! 🚀**

Explore the Multi-Agent A2A system interactively and build amazing agent-based applications!
