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


# Quick Start

## Install Dependencies

```bash
python -m venv venv

venv\Scripts\activate

python -m pip install --upgrade pip

pip install -r requirements.txt
```

## Install Ollama Models

https://ollama.com/download

```bash
ollama pull llama3.2:3b

ollama pull gemma2:2b

ollama list
```

## Launch Streamlit UI

```bash
python -m streamlit run streamlit_app.py
```

## Run Model Evaluation

```bash
python llms/model_comparison.py
```

## Database Initialization

The project uses SQLite as the backend database. Before running the application for the first time, initialize the database and load the sample data.

### Create Database Tables

Run the database initialization script:

```bash
python database/init_db.py
```

This creates the following tables:

- `g116_spra_customers`
- `g116_spra_appliances`
- `g116_spra_visits`
- `g116_spra_memory`

### Load Sample Data

Run:

```bash
python database/load_sample_data.py
```

The script inserts sample customers and appliances required for testing the application.

### Verify Database Setup

Launch the Streamlit application:

```bash
python -m streamlit run streamlit_app.py
```

The Customer dropdown should display:

- C001 - Alice Johnson
- C002 - Bob Smith
- C004 - John Smith
- C005 - Bob Smith

### Sample Appliance IDs

For testing warranty checks and technician bookings:

| Appliance ID | Customer |
|-------------|----------|
| A101 | Alice Johnson |
| A102 | Alice Johnson |
| A103 | Bob Smith |
| A104 | Bob Smith |
| A105 | Customer C003 |
| A106 | Customer C003 |
| A107 | John Smith |
| A108 | John Smith |

### Example Test Requests

```text
Check warranty on A101

Book service for A101 on 2026-12-20

Show bookings

Cancel visit <visit_id>

Remember contact SMS

Show preferred contact

What do you remember about me

Show recent requests

Memory stats

Token budget
```

Expected behavior:

- Warranty status is retrieved from appliance records.
- Service visits require confirmation before booking.
- Cancellations require confirmation before execution.
- Customer preferences are stored in long-term memory.
- Conversation context is maintained using short-term memory.
