# DataOps AI – Intelligent Data Pipeline Troubleshooting Assistant

An AI-powered assistant designed to help Data Engineers investigate, troubleshoot, and resolve data pipeline failures using LLMs, RAG, Agentic AI, and real-time data platform integrations.

## 1. Project Overview

DataOps AI is an intelligent troubleshooting platform that helps Data Engineers identify why data pipelines fail, run slowly, or produce unexpected results.

Instead of manually investigating logs, checking execution history, and searching documentation, engineers can ask questions in natural language.

The system aims to collect relevant pipeline information, analyze errors, retrieve historical incidents, and generate evidence-based root cause analysis with recommended solutions.

**Example:**

A Data Engineer asks:

> Why did my PySpark pipeline fail during the transformation stage?

DataOps AI aims to:

1. Identify the relevant pipeline execution.
2. Retrieve execution logs and error messages.
3. Analyze Spark exceptions and execution details.
4. Search technical documentation and historical incidents.
5. Identify the probable root cause.
6. Recommend corrective actions.
7. Request human approval before sensitive production operations.

## 2. Business Problem

In production data engineering environments, pipelines can fail for multiple reasons:

- Data quality issues.
- Schema mismatches.
- Null values and duplicate records.
- Spark executor failures.
- Memory and resource limitations.
- Data skew and shuffle problems.
- SQL query failures.
- Snowflake warehouse issues.
- API and connectivity failures.
- Airflow DAG execution failures.

Engineers often need to investigate multiple systems independently.

This process consumes time and delays downstream reporting, analytics, and business operations.

### Our Solution

Build a centralized AI-powered troubleshooting assistant that connects with data engineering platforms and provides:

- Automated log analysis.
- Root cause identification.
- Historical incident retrieval.
- Technical documentation search.
- Intelligent troubleshooting recommendations.
- Multi-agent investigation.
- Human approval for sensitive operations.

## 3. System Architecture

```text
                 Data Engineer
                       |
                       v
                 Streamlit UI
                       |
                       v
                  FastAPI
                       |
                       v
               LangGraph Workflow
                       |
          +------------+-------------+
          |            |             |
          v            v             v
      Airflow       Spark          SQL
       Agent        Agent          Agent
          |            |             |
          +------------+-------------+
                       |
                       v
                   RAG Agent
                       |
              +--------+--------+
              |                 |
              v                 v
          Embeddings        Vector DB
              |                 |
              +--------+--------+
                       |
                       v
                Root Cause Analysis
                       |
                       v
                Human Approval
                       |
                       v
               Recommended Action
```

### Data Sources and Integrations

The planned system will connect with:

- Apache Airflow – DAG execution status and task logs.
- Apache Spark – application logs and execution information.
- Snowflake – warehouse queries and query history.
- SQLite – incident metadata and troubleshooting history.
- Vector Database – technical documentation and historical incident retrieval.

## 4. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | User interface |
| Backend | FastAPI | API services |
| LLM | Qwen3 4B | Local language model |
| LLM Runtime | Ollama | Local model execution |
| LLM Framework | LangChain | LLM integration |
| Agent Orchestration | LangGraph | Stateful agent workflows |
| Embeddings | Sentence Transformers | Text embeddings |
| Vector Database | Qdrant (planned) | Semantic search |
| Metadata Database | SQLite | Incident metadata |
| Data Warehouse | Snowflake | Warehouse integration |
| Processing | PySpark | Data processing investigation |
| Pipeline Orchestration | Airflow | Pipeline execution investigation |
| Tool Integration | MCP | Standardized tool access |
| Deployment | Docker | Containerization (planned) |

## 5. Project Structure

```text
dataops/
│
├── app/
│   ├── __init__.py
│   └── main.py
│
├── frontend/
│   └── streamlit_app.py
│
├── requirements.txt
├── snowflake_test.py
├── .gitignore
└── README.md
```

Additional folders and modules will be introduced as the project grows.

Planned modules include:

```text
dataops/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database/
│   ├── agents/
│   ├── tools/
│   ├── rag/
│   ├── graph/
│   └── mcp/
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   ├── sample_logs/
│   └── sample_incidents/
│
├── tests/
│
├── requirements.txt
├── snowflake_test.py
├── .env.example
├── .gitignore
└── README.md
```

## 6. Prerequisites

Install the following:

- Python 3.13 or a compatible Python version.
- Git.
- VS Code.
- Ollama.
- Snowflake account (Free Edition is sufficient for the initial integration).

### Install Ollama

Download Ollama:

https://ollama.com/download

Pull the Qwen3 model:

```powershell
ollama pull qwen3:4b
```

Verify the model:

```powershell
ollama list
```

## 7. Local Setup

### Step 1: Clone the repository

```powershell
git clone https://github.com/gautam2101/dataops.git
```

Move into the project directory:

```powershell
cd dataops
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install --upgrade pip
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Verify dependencies

```powershell
python -m pip check
```

### Step 5: Verify Ollama

```powershell
ollama list
```

Ensure `qwen3:4b` is available.

## 8. Running the Application

The application currently has two main services.

### Terminal 1 – Start FastAPI Backend

From the project root:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### Terminal 2 – Start Streamlit Frontend

Open another terminal and activate the virtual environment if necessary.

Run:

```powershell
python -m streamlit run frontend/streamlit_app.py
```

Frontend URL:

http://localhost:8501

## 9. Current API Endpoints

### GET /health

Checks whether the FastAPI application is running.

Example response:

```json
{
  "status": "healthy"
}
```

### POST /chat

Accepts a question and generates an answer using the local Qwen3 model through Ollama.

Example request:

```json
{
  "question": "What is PySpark? Explain in 3 sentences."
}
```

Example response structure:

```json
{
  "question": "What is PySpark?",
  "answer": "PySpark is the Python API for Apache Spark...",
  "llm_processing_seconds": 25.68,
  "api_processing_seconds": 25.69
}
```

The execution times above are illustrative.

## 10. Logging and Performance Monitoring

The FastAPI backend uses Python's logging module to record application events.

Example:

```text
2026-12-05 18:10:00 | INFO | app.main | Received chat request
2026-12-05 18:10:25 | INFO | app.main | LLM processing completed in 25.00 seconds
2026-12-05 18:10:25 | INFO | app.main | Total API processing time: 25.01 seconds
```

The application measures:

- LLM processing time.
- Total API processing time.
- Request failures and exceptions.

This will help us monitor performance and investigate application issues.

## 11. Implementation Roadmap

The project will be developed incrementally.

| Phase | Implementation | Status |
|---|---|---|
| 1 | Project setup and virtual environment | Completed |
| 2 | FastAPI backend | Implemented |
| 3 | Ollama and Qwen3 integration | Implemented |
| 4 | Streamlit frontend | Implemented |
| 5 | Logging and execution-time monitoring | In progress |
| 6 | SQLite database integration | Planned |
| 7 | Snowflake integration | Initial testing |
| 8 | Sample pipeline logs and incident data | Planned |
| 9 | Troubleshooting tools | Planned |
| 10 | RAG implementation | Planned |
| 11 | MCP server and tools | Planned |
| 12 | LangGraph multi-agent workflow | Planned |
| 13 | Human approval workflow | Planned |
| 14 | Testing and evaluation | Planned |
| 15 | Docker deployment | Planned |

## 12. Future Capabilities

### Intelligent Root Cause Analysis

Analyze pipeline logs and identify probable failure reasons.

### RAG-Based Troubleshooting

Retrieve relevant information from:

- Spark documentation.
- Airflow documentation.
- Snowflake documentation.
- Internal troubleshooting guides.
- Historical pipeline incidents.

### Agentic AI

Build specialized agents:

- Airflow Agent.
- Spark Agent.
- SQL Agent.
- RAG Agent.

LangGraph will coordinate these agents and maintain investigation state.

### MCP Integration

Expose data engineering operations through MCP tools so agents can interact with supported systems using standardized interfaces.

### Human-in-the-Loop

Sensitive operations such as restarting production pipelines or retrying failed tasks will require human approval.

## 13. Security Considerations

- Keep API keys and database credentials in environment variables.
- Never commit `.env` files.
- Exclude virtual environments and Python cache files from Git.
- Use read-only database access wherever possible.
- Require human approval before sensitive production operations.
- Avoid exposing database credentials or sensitive logs in API responses.

## 14. Project Goal

The ultimate goal is to build a practical, production-oriented AI assistant for Data Engineers that reduces manual troubleshooting effort and improves pipeline reliability.

**DataOps AI = Data Engineering + RAG + Agentic AI + MCP + Intelligent Troubleshooting**

---

## Author

**Gautam Kumar**

Data Engineer | AI Engineering | Agentic AI

GitHub: https://github.com/gautam2101/dataops

