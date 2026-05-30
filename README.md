# 🚀 Smart Readme & Dev-Onboarding MCP Server

A production-grade Model Context Protocol (MCP) server built in Python using the FastMCP framework. This server exposes native capabilities directly into LLM clients (such as Cursor, Cline, or VS Code), enabling AI development agents to seamlessly map large codebases, audit environment configurations, and extract architectural syntax structures.

This project is built 100% using free-tier development frameworks, optimizing background tasks to provide context to models safely and efficiently.

## ✨ Core Features & Tool Schemas

This server registers three explicit endpoints with your AI client, using precise typing and input constraints to eliminate model hallucinations:

### 1. `map_codebase_topology`
* **Purpose:** Recursively scans local folders to build an abstract architectural directory tree.
* **Token Optimization:** Uses strict directory exclusions (`node_modules`, `.venv`, `.git`) to prevent bloating the LLM's context window.

### 2. `verify_local_env`
* **Purpose:** Safely checks active local environment variables against project templates (like `.env.example`).
* **Privacy First:** Identifies missing or misplaced keys **without** ever reading, exposing, or transferring the actual configuration values to cloud LLM providers.

### 3. `find_architectural_patterns`
* **Purpose:** Runs case-insensitive keyword filtering to locate existing coding practices (e.g., how the project handles database connections or exceptions) and returns a targeted code snippet wrapper.

## 📦 Tech Stack

- **Core Protocol:** Model Context Protocol (MCP)
- **Framework:** FastMCP 3.x (Python SDK)
- **Language:** Python 3.10+
- **Standard Dependencies:** `pathlib`, `os` (Zero heavy bloat or paid external service APIs required)

## Screenshots
![Cline Output](images/1.png)
![Cline Output](images/2.png)
![Cline Output](images/3.png)

## Sample Prompts
"Use your map_codebase_topology tool to scan the repository at /proj/smart-readme-mcp and print out the directory structure tree."

"Analyze the repository structure at /proj/smart-readme-mcp using your layout mapping tool. Give me a breakdown of the codebase architecture, explaining what the core entry points, source files, and configuration folders are responsible for."

"I am new to the codebase at /proj/smart-readme-mcp. Use your tools to inspect the project layout and give me a clear walkthrough of where things are located so I know where to start looking at the code."

## 🚀 Local Installation & Setup

### 1. Clone & Initialize Environment
```bash
# Clone your repository
git clone [https://github.com/YOUR_USERNAME/smart-readme-mcp.git](https://github.com/YOUR_USERNAME/smart-readme-mcp.git)
cd smart-readme-mcp

# Setup free local virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install official protocol framework
pip install --upgrade fastmcp

# Test using
fastmcp inspect server.py
```




