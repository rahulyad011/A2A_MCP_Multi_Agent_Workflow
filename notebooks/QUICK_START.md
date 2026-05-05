# Quick Start Guide - Multi-Agent A2A Notebooks

## 🚀 5-Minute Quick Start

### 1. Install Jupyter (if not already installed)

```bash
pip install jupyter notebook
```

### 2. Navigate to Notebooks Directory

```bash
cd notebooks
```

### 3. Start Jupyter Notebook

```bash
jupyter notebook
```

This will open Jupyter in your browser at `http://localhost:8888`

### 4. Open the Notebook

Click on `multi_agent_a2a_playground.ipynb`

### 5. Run Your First Cells

Press `Shift + Enter` to execute each cell sequentially.

Start with the "Setup" section to import libraries and configure paths.

## 📖 What Can You Do?

### Without Running Agents (Standalone Mode)

✅ **Learn System Architecture**
- View architecture diagrams
- Understand component relationships
- Study A2A protocol

✅ **Test Individual Components**
- Load and inspect configurations
- Create RAG agent and add documents
- Test input/output transformations
- Build custom agents (Calculator example)

✅ **Experiment with Code**
- Parse iris classification inputs
- Create A2A messages
- Test agent factory patterns

### With Running Agents (Full Integration Mode)

✅ **All of the above, plus:**

✅ **End-to-End Testing**
- Send queries to live agents
- Test orchestrator routing
- Monitor agent communication
- Debug real-time issues

✅ **Live Agent Communication**
- Query RAG agent for documents
- Generate image captions
- Classify iris flowers
- Test custom routing logic

## 🎯 Recommended Learning Path

### Beginner (30 minutes)

1. **Section 1**: System Architecture Overview
2. **Section 2A**: Configuration System
3. **Section 2C**: Simple RAG Agent (hands-on)
4. **Section 5**: Create Calculator Agent

### Intermediate (1 hour)

1. Complete **Section 2** (all components A-F)
2. **Section 3**: A2A Protocol Deep Dive
3. **Section 5**: Build custom agent from scratch

### Advanced (2+ hours)

1. Deep dive into **Section 2B** (Orchestrator)
2. **Section 4**: End-to-End Testing (requires running agents)
3. Implement custom transformations in **Section 2E**
4. **Section 6**: Apply troubleshooting techniques

## 🔧 Starting Agents (Optional)

For full end-to-end testing, start all agents:

```bash
# From project root (not notebooks directory)
cd ..
bash scripts/start_agents.sh
```

This starts:
- RAG Agent (port 10002)
- Image Caption Agent (port 10004)
- Iris Classifier Agent (port 10005)
- Orchestrator Agent (port 10003)

## 💡 Pro Tips

1. **Run cells in order** - The notebook is designed sequentially
2. **Read markdown cells** - They explain what each code cell does
3. **Experiment freely** - Modify code to test different scenarios
4. **Use Shift+Enter** - Fastest way to execute cells
5. **Restart kernel if stuck** - `Kernel > Restart & Clear Output`

## ❓ Common Questions

**Q: Do I need to start agents to use the notebook?**
A: No! Most sections work standalone. Agents are only needed for Section 4 (End-to-End Testing).

**Q: Can I run cells out of order?**
A: Some cells depend on previous cells (imports, variable definitions). Best to run sequentially first.

**Q: What if I get an import error?**
A: Make sure you're in the notebooks directory and dependencies are installed (`uv sync` or `pip install -r requirements.txt`).

**Q: How do I save my changes?**
A: Jupyter auto-saves, but you can manually save with `Ctrl+S` (Windows/Linux) or `Cmd+S` (Mac).

**Q: Can I add my own cells?**
A: Absolutely! Press `B` (in command mode) to insert a cell below, or use the `+` button in the toolbar.

## 📚 Additional Resources

- **Full README**: `README.md` - Comprehensive guide
- **Project Docs**: `../docs/` - Architecture and design docs
- **Source Code**: `../src/` - Implementation reference

## 🎉 Ready to Start?

```bash
cd notebooks
jupyter notebook
# Open multi_agent_a2a_playground.ipynb
# Press Shift+Enter to run cells
```

**Happy Learning!** 🚀
