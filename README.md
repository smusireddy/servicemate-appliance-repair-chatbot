# ServiceMate: AI-Powered Appliance Repair Agent
### AI-Powered Appliance Repair Agent with Warranty Checks, Technician Bookings, Memory, and ReAct Workflows

ServiceMate is an intelligent conversational AI assistant that automates appliance-service interactions using local LLMs, structured reasoning, memory management, and tool calling.

# About the Project

ServiceMate is an AI-powered appliance repair assistant designed to automate common customer support interactions for appliance servicing and maintenance. The system combines Large Language Models (LLMs), ReAct (Reasoning + Acting) workflows, memory management, and tool calling to provide an intelligent conversational experience.

The assistant can:

- Check appliance warranty status
- Schedule technician visits
- Cancel existing service visits
- View upcoming bookings
- Remember customer preferences such as preferred contact method
- Retrieve and manage saved memory
- Maintain short-term conversational context
- Recover gracefully from backend failures using retry mechanisms

The project uses local LLMs through Ollama and evaluates multiple models including Llama 3.2 3B and Gemma 2B for intent classification and structured information extraction. User requests are converted into structured JSON outputs that drive the agent's decision-making process.

## Architecture

User Request

↓  

LLM Intent Extraction

↓  

Structured JSON Output

↓  

Validation Layer

↓  

ReAct Agent

↓  

Tool Execution

↓  

Response Generation

## Key Features

- Prompt-engineered intent extraction
- Structured JSON response generation
- ReAct reasoning workflow
- Tool-based action execution
- Long-term customer memory
- Short-term conversational memory
- Confirmation workflow for sensitive actions
- Retry and recovery mechanisms
- Model performance comparison
- Interactive Streamlit user interface

## Technology Stack

- Python
- Ollama
- Llama 3.2 3B
- Gemma 2B
- Streamlit
- SQLite
- ReAct Agent Architecture

The project demonstrates how modern AI agents can combine reasoning, memory, and external tools to perform real-world customer service tasks while maintaining reliability, explainability, and user control.


# **Installation Commands**

**Create virtual environment**

python -m venv venv

**Activate virtual environment (Windows)**

venv\Scripts\activate

**Upgrade pip**

python -m pip install --upgrade pip

**Install dependencies**

pip install -r requirements.txt

# **Ollama Setup**

**Install Ollama**

https://ollama.com/download

**Pull models**

ollama pull llama3.2:3b

ollama pull gemma2:2b

**Verify**

ollama list


# Quick Start

## Install Dependencies

```bash
python -m venv venv

venv\Scripts\activate

python -m pip install --upgrade pip

pip install -r requirements.txt
```

## Install Ollama Models

```bash
ollama pull llama3.2:3b

ollama pull gemma2:2b
```

## Launch Streamlit UI

```bash
python -m streamlit run streamlit_app.py
```

## Run Model Evaluation

```bash
python llms/model_comparison.py
```
