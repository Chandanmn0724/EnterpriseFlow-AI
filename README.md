# EnterpriseFlow AI – Agentic Workflow Automation Platform

**AI-Powered Enterprise IT Support and Workflow Automation using LangGraph, MCP, RAG and Local LLMs**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-Agent%20Orchestration-green" />
  <img src="https://img.shields.io/badge/MCP-Tool%20Integration-purple" />
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-black?logo=ollama" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" />
  <img src="https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react" />
  <img src="https://img.shields.io/badge/ChromaDB-Vector%20Database-orange" />
  <img src="https://img.shields.io/badge/SQLite-Database-blue?logo=sqlite" />
</p>

---

## 1. Project Overview

EnterpriseFlow AI is an AI-powered enterprise IT support and workflow automation platform that demonstrates how AI agents can understand employee requests, make decisions, retrieve relevant information, and execute predefined support operations.

The platform uses **LangGraph** to orchestrate AI agent workflows and **Model Context Protocol (MCP)** to connect AI agents with enterprise support tools.

A locally running Large Language Model (LLM), powered by Ollama and Qwen2.5:3B, processes employee requests and helps determine the appropriate workflow.

The application integrates Retrieval-Augmented Generation (RAG) for IT troubleshooting, a knowledge graph for employee information, and SQLite for persistent support ticket management.

A React-based dashboard provides an interface for submitting support requests, viewing tickets, assigning support agents, and monitoring ticket status.

The main objective of this project is to understand practical applications of Agentic AI, workflow orchestration, tool integration, and enterprise workflow automation.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend application development |
| LangGraph | AI agent workflow orchestration |
| Ollama | Local LLM execution |
| Qwen2.5:3B | Local language model |
| MCP | Standardized AI tool integration |
| FastAPI | Backend API development |
| React.js | Frontend development |
| TypeScript | Frontend type safety |
| ChromaDB | Vector database for RAG |
| Sentence Transformers | Text embeddings |
| RDFLib | Knowledge graph implementation |
| SPARQL | Knowledge graph queries |
| SQLite | Persistent ticket storage |
| Git | Version control |
| GitHub | Source code management |

## 3. System Architecture

The following diagram illustrates the architecture and workflow of EnterpriseFlow AI.

```mermaid
flowchart TD
    A[Employee] --> B[React Dashboard]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Agent]

    D --> E[Intent Classification]

    E -->|Account Request| F[MCP Tools]
    E -->|IT Support Request| G[RAG Pipeline]
    E -->|Employee Information| H[Knowledge Graph]
    E -->|Other Request| I[Fallback Response]

    F --> J[Employee Lookup]
    F --> K[Account Status Check]
    F --> L[Ticket Management]

    G --> M[ChromaDB]
    G --> N[Ollama Qwen2.5:3B]

    H --> O[RDFLib and SPARQL]

    L --> P[SQLite Database]

    P --> Q[Ticket Dashboard]
    D --> R[AI Response]
    R --> B
```

## 4. Key Features

- **AI-Powered Request Classification:** Classifies employee requests and routes them to the appropriate workflow.
- **LangGraph Agent Orchestration:** Coordinates AI agent nodes and conditional workflows.
- **MCP Tool Integration:** Connects AI workflows with employee lookup, account status, and ticket management tools.
- **RAG-Based IT Support:** Retrieves relevant troubleshooting information from a knowledge base using ChromaDB.
- **Local LLM Integration:** Uses Ollama and Qwen2.5:3B for local language model execution.
- **Knowledge Graph Integration:** Uses RDFLib and SPARQL to retrieve structured employee information.
- **Automated Ticket Creation:** Creates support tickets for applicable account-related issues.
- **Ticket Management:** Supports ticket status updates and support agent assignment.
- **Persistent Storage:** Stores ticket information in SQLite.
- **Interactive Dashboard:** Provides a React and TypeScript interface for support operations.
- **REST API Integration:** Connects frontend and backend functionality through FastAPI.

## 5. Project Structure

```text
EnterpriseFlow-AI/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── basic_graph.py
│   │   │   ├── conditional_graph.py
│   │   │   ├── intelligent_agent.py
│   │   │   ├── mcp_integration.py
│   │   │   └── enterprise_graph.py
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── main.py
│   │   │
│   │   ├── knowledge_graph/
│   │   │   ├── knowledge_graph.py
│   │   │   └── knowledge_graph_tools.py
│   │   │
│   │   ├── mcp_server/
│   │   │   ├── __init__.py
│   │   │   ├── server.py
│   │   │   ├── client_test.py
│   │   │   └── ticket_test.py
│   │   │
│   │   └── rag/
│   │       ├── rag_chat.py
│   │       └── rag_pipeline.py
│   │
│   └── data/
│       └── knowledge_base/
│           └── network_troubleshooting.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.tsx
│   ├── package.json
│   └── ...
│
├── requirements.txt
├── .gitignore
└── README.md
```

## 6. AI Agent and Workflow Orchestration

LangGraph is used to coordinate AI agent workflows and route employee requests based on their intent.

### Request Categories

| Request Category | Workflow |
|---|---|
| ACCOUNT | Employee lookup, account status checking, and ticket creation |
| IT_SUPPORT | Retrieve troubleshooting information using RAG |
| KNOWLEDGE_GRAPH | Retrieve structured employee information |
| OTHER | Return an appropriate fallback response |

### Example: Locked Account Workflow

1. An employee submits an account-related support request.
2. LangGraph classifies the request.
3. The account workflow invokes the MCP integration.
4. The employee lookup tool retrieves employee information.
5. The account status tool checks the employee's account.
6. If the account is locked, a support ticket can be created.
7. The ticket is stored in SQLite.
8. The dashboard displays the ticket information.

### Workflow Components

| Component | Responsibility |
|---|---|
| LangGraph | Controls workflow execution |
| MCP | Provides access to support tools |
| RAG | Retrieves troubleshooting documents |
| ChromaDB | Stores and searches document embeddings |
| RDFLib | Represents employee relationships |
| Ollama | Runs the local language model |

## 7. MCP Tool Integration

The Model Context Protocol (MCP) provides a standardized interface for exposing tools to AI applications.

The project implements the following support tools:

| MCP Tool | Description |
|---|---|
| `search_employee` | Retrieves employee information |
| `check_account_status` | Checks an employee's account status |
| `create_support_ticket` | Creates a new support ticket |
| `get_ticket_details` | Retrieves ticket information |
| `list_support_tickets` | Lists support tickets |

The MCP server integrates with SQLite to persist support ticket information.

### Ticket Management

The platform supports:

- Creating support tickets.
- Assigning tickets to support agents.
- Updating ticket status.
- Retrieving tickets by employee ID.
- Tracking active and resolved tickets.

Supported ticket statuses:

- OPEN
- IN PROGRESS
- RESOLVED

## 8. Retrieval-Augmented Generation (RAG)

The project implements Retrieval-Augmented Generation to provide IT troubleshooting assistance using a predefined knowledge base.

### RAG Workflow

1. Troubleshooting documents are loaded from the knowledge base.
2. Documents are divided into smaller text chunks.
3. Sentence Transformers generates document embeddings.
4. ChromaDB stores the embeddings.
5. Relevant documents are retrieved based on the employee's query.
6. Retrieved context is passed to the local language model.
7. The model generates a response using the retrieved information.

### Technologies Used

- ChromaDB
- Sentence Transformers
- LangChain
- Ollama
- Qwen2.5:3B

### Knowledge Base Topics

- Network connectivity issues
- VPN troubleshooting
- DNS problems
- Slow internet connections
- IT support escalation procedures

## 9. Knowledge Graph Integration

RDFLib is used to build a knowledge graph representing employee information and relationships.

The knowledge graph contains structured information such as:

- Employee IDs
- Employee names
- Departments
- Account status

SPARQL queries are used to retrieve employee information from the graph.

This provides a structured approach to accessing enterprise information alongside document-based retrieval.

## 10. FastAPI Backend and REST API Endpoints

FastAPI connects the frontend dashboard with the AI agent and backend services.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns backend welcome response |
| GET | `/health` | Checks backend health |
| POST | `/support` | Submits an IT support request |
| GET | `/tickets` | Retrieves support tickets |
| GET | `/tickets/{ticket_id}` | Retrieves a specific ticket |
| GET | `/employees/{employee_id}/tickets` | Retrieves employee tickets |
| PATCH | `/tickets/{ticket_id}/status` | Updates ticket status |
| GET | `/agents` | Retrieves support agents |
| PATCH | `/tickets/{ticket_id}/assign` | Assigns a ticket to an agent |

### API Documentation

FastAPI provides interactive API documentation through Swagger UI.

```text
http://127.0.0.1:8000/docs
```

## 11. Project Screenshots

Screenshots of the working EnterpriseFlow AI application can be added here to demonstrate the dashboard and backend functionality.

### 11.1 EnterpriseFlow AI Dashboard

Shows the main dashboard, AI agent overview, and operations center.

<!-- Add screenshot at screenshots/enterprise-dashboard.png -->

### 11.2 AI Support Request

Shows an employee submitting an IT support request and receiving an AI-generated response.

<!-- Add screenshot at screenshots/ai-support-request.png -->

### 11.3 Ticket Management

Shows support ticket information, ticket status, and agent assignment.

<!-- Add screenshot at screenshots/ticket-management.png -->

### 11.4 FastAPI Swagger Documentation

Shows the available backend REST API endpoints.

<!-- Add screenshot at screenshots/fastapi-swagger.png -->

## 12. Run the Project Locally

### Prerequisites

Make sure the following tools are installed:

- Python 3.13
- Node.js and npm
- Git
- Ollama
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Chandanmn0724/EnterpriseFlow-AI.git
cd EnterpriseFlow-AI
```

### Step 2: Create a Python Virtual Environment

```powershell
py -3.13 -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Backend Dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Download the Local LLM

Make sure Ollama is installed and running.

Download Qwen2.5:3B:

```bash
ollama pull qwen2.5:3b
```

Test the model:

```bash
ollama run qwen2.5:3b
```

### Step 5: Start the Backend

From the project root directory:

```powershell
python -m uvicorn app.api.main:app --reload --app-dir backend
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 6: Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### Step 7: Access the Application

Open the following address in your browser:

```text
http://localhost:5173
```

The React dashboard communicates with the FastAPI backend to submit support requests and manage tickets.

## 13. Learning Outcomes and Future Enhancements

### Learning Outcomes

Through this project, I gained practical experience in:

- Understanding Agentic AI concepts and workflow orchestration.
- Building AI agent workflows using LangGraph.
- Integrating MCP tools with AI applications.
- Running local LLMs using Ollama.
- Implementing Retrieval-Augmented Generation.
- Working with ChromaDB and vector embeddings.
- Building knowledge graphs using RDFLib and SPARQL.
- Developing REST APIs using FastAPI.
- Building interactive applications using React and TypeScript.
- Implementing persistent ticket management using SQLite.
- Integrating multiple AI and backend components into one application.

### Future Enhancements

- Integrate with enterprise identity systems such as Active Directory.
- Integrate external ticketing platforms such as ServiceNow.
- Add authentication and role-based access control.
- Implement human approval for sensitive operations.
- Improve RAG evaluation and response accuracy.
- Add specialized AI agents for different enterprise workflows.
- Implement Docker-based deployment and CI/CD automation.
- Add monitoring, logging, and production deployment.

**Project Scope:** EnterpriseFlow AI is currently an MVP demonstrating agentic workflows using sample employee and support-agent data. It is not yet integrated with real enterprise identity or ticketing infrastructure.

## 14. Author

**Chandan M N**

B.E. – Artificial Intelligence and Data Science

GitHub: [Chandanmn0724](https://github.com/Chandanmn0724)

Project Repository: [EnterpriseFlow-AI](https://github.com/Chandanmn0724/EnterpriseFlow-AI)

Built with Python, LangGraph, MCP, Ollama, FastAPI and React.

*Exploring Agentic AI through practical enterprise automation projects.*