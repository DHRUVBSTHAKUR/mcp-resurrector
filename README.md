# 🤖 The Resurrector: Autonomous Code-Fixing Agent

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/AI-LangGraph-orange)
![Docker](https://img.shields.io/badge/Sandbox-Docker-2496ED?logo=docker&logoColor=white)
![Gemini](https://img.shields.io/badge/Model-Gemini_1.5_Flash-8E75B2)
![UV](https://img.shields.io/badge/Package_Manager-UV-FF6B6B)

**The Resurrector** is an autonomous AI agent capable of detecting, analyzing, and fixing syntax errors in Python scripts without human intervention. It runs in a secure, sandboxed Docker environment to ensure safety.

---

## 🏗️ Architecture

The agent uses a **ReAct (Reason + Act)** loop architecture powered by LangGraph. It oscillates between "Thinking" (Gemini) and "Doing" (Docker Sandbox) until the task is complete.

```mermaid
graph TD
    User([User]) -->|1. Provides Broken Code| Agent(LangGraph Agent)
    
    subgraph "The Brain (Reasoning)"
        Agent -->|2. Send State| LLM[Gemini 1.5 Flash]
        LLM -->|3. Return Plan/Tool Call| Agent
    end
    
    subgraph "The Hands (Execution)"
        Agent -->|4. Execute Tool| Sandbox[Docker Container<br>Alpine Linux]
        Sandbox -->|5. Return Output/Error| Agent
    end
    
    Agent -->|6. Loop until Fixed| Agent
    Agent -->|7. Mission Complete| User

    style Agent fill:#f9f,stroke:#333,stroke-width:2px
    style Sandbox fill:#bbf,stroke:#333,stroke-width:2px
    style LLM fill:#dfd,stroke:#333,stroke-width:2px

# MCP Resurrector 🤖🔥

## ✨ Features

🛡️ **Sandboxed Execution**  
All code runs inside an isolated Alpine Linux Docker container. If the AI writes malicious code, your host machine stays safe.

🧠 **Persistent Memory**  
Uses LangGraph state management to remember past attempts, preventing "goldfish memory" loops.

🔄 **Self-Healing**  
The agent can detect missing dependencies (e.g., installing Python automatically) and recover from API crashes.

⚡ **Fast & Cheap**  
Optimized for Google's **Gemini 1.5 Flash (Latest)** model for sub-second reasoning steps.

🔧 **Modern Tooling**  
Built with **uv** for fast dependency management and **pyproject.toml** for modern Python packaging.

---

🚀 Getting Started
Prerequisites
Python 3.12+ (managed via uv - recommended)

Docker Desktop (must be running)

Google Gemini API Key (Get free key here)

Installation
Clone the repository:

bash
git clone https://github.com/yourusername/mcp-resurrector.git
cd mcp-resurrector
Install dependencies using uv (Recommended):

bash
uv sync
Configure Environment:
Copy the example environment file and add your API key:

bash
cp .env.example .env
Then edit .env and add your Google API key:

env
GOOGLE_API_KEY=your_actual_api_key_here
📁 Project Structure
text
mcp-resurrector/
├── agent.py              # Main agent (LangGraph implementation)
├── main.py              # Alternative entry point
├── sandbox.py           # Docker container management
├── server.py            # Server mode (if applicable)
├── check_models.py      # Gemini model verification
├── pyproject.toml       # Project dependencies (uv/pip)
├── uv.lock              # Locked dependencies (uv)
├── .env                 # Environment variables (API key)
├── .env.example         # Environment template
├── .python-version      # Python version specification (3.12)
├── .gitignore           # Git ignore rules
├── README.md            # This file
└── __pycache__/         # Python cache directory
💻 Usage
Run the main agent:
bash
uv run agent.py
Alternative entry points:
bash
# Run with main.py (same as agent.py)
uv run main.py

# Start the server mode (if applicable)
uv run server.py

# Check available Gemini models
uv run check_models.py
What happens next?
The agent spins up a lightweight Alpine Linux container.

It creates a file named broken.py with a deliberate syntax error.

It runs the file, captures the crash log, and analyzes the error.

It rewrites the file with the fix and verifies the solution.

Success: The container is automatically destroyed (cleaned up).

🔧 How It Works
Initialization: Creates Docker container with Python environment

Error Detection: Executes code and captures stderr output

Analysis: Gemini analyzes error patterns and suggests fixes

Iteration: Applies fixes, re-tests, and repeats until successful

Verification: Runs final validation tests

Cleanup: Removes container and temporary files

📝 Example Output
bash
$ uv run agent.py
🤖 The Resurrector v1.0
🔧 Starting sandbox container...
⚠️  Found syntax error in broken.py
🧠 Analyzing: Missing colon at line 3
✏️  Applying fix...
✅ Code fixed successfully!
🏁 Original error: SyntaxError: invalid syntax
🏁 Fixed output: "Hello, World!"
🧹 Cleaning up container...
⚙️ Configuration
Environment variables in .env:

env
GOOGLE_API_KEY=your_key_here
# Optional settings:
# MODEL=gemini-1.5-flash  # Alternative: gemini-1.5-pro
# MAX_ITERATIONS=10       # Maximum fix attempts
# TIMEOUT_SECONDS=30      # Execution timeout
# DOCKER_IMAGE=python:3.12-alpine  # Custom container
👨‍💻 Development
Setting up the development environment:
bash
# Clone and install with dev dependencies
git clone [repo-url]
cd mcp-resurrector
uv sync --dev

# Activate virtual environment
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Run tests (when available)
# uv run pytest

# Format code
uv run black .
uv run isort .
🛠️ Tech Stack
Orchestration: LangGraph

LLM: Google Gemini 1.5 Flash via langchain-google-genai

Environment: Docker SDK for Python

Package Manager: uv (Astral) - see pyproject.toml for dependencies

Python: 3.12+ (specified in .python-version)

⚠️ Limitations & Roadmap
Current Limitations:
Only fixes Python syntax errors (not logic errors)

Requires Docker daemon running

Limited to single-file scripts

Future Features:
Multi-language support

Logic error detection

Web interface

GitHub integration

Batch processing

🐛 Troubleshooting
Issue	Solution
Docker not running	Start Docker Desktop
Permission denied	Run sudo usermod -aG docker $USER
API quota exceeded	Check Google AI Studio dashboard
Container timeout	Increase TIMEOUT_SECONDS in .env
uv command not found	Install uv: `curl -LsSf https://astral.sh/uv/install.sh	sh`
📄 License
MIT License - see LICENSE file for details.

🙏 Acknowledgements
Built with LangGraph

Powered by Google Gemini

Inspired by AutoGPT and similar autonomous agents

Package management by Astral UV

Ready to resurrect some code? Run uv run agent.py and watch the magic happen! 🚀

text

Copy this entire block and paste it into your `README.md` file. The formatting is preserved with proper Markdown syntax.
