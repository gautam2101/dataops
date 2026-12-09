# 🤖 DataOps AI — Intelligent Data Pipeline Troubleshooting Assistant

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B)
![Agentic AI](https://img.shields.io/badge/Agentic-AI-purple)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

## 📌 Project Overview

DataOps AI is an intelligent data pipeline troubleshooting assistant designed to help Data Engineers investigate pipeline failures, identify root causes, analyze historical incidents, and generate actionable recommendations.

The project combines Data Engineering, Generative AI, Agentic AI, Retrieval-Augmented Generation (RAG), and Model Context Protocol (MCP) to build a centralized troubleshooting platform for:

- Snowflake
- dbt
- Apache Airflow
- PySpark
- Batch and incremental pipelines
- Real-time streaming pipelines

The project currently has a working local prototype and is evolving toward a multi-agent diagnostic platform.

---

## 🎯 Business Problem

Data Engineers frequently face production issues such as:

- Pipeline and job failures
- Out-of-memory errors
- Slow SQL queries
- Data skew and partitioning issues
- Airflow DAG failures
- dbt model and test failures
- Snowflake warehouse performance issues
- Data quality issues
- Streaming pipeline failures
- Schema changes

Investigating these issues manually requires engineers to access multiple platforms, analyze logs, review historical incidents, and identify possible root causes.

DataOps AI aims to reduce manual investigation effort by centralizing diagnostic information and providing evidence-based troubleshooting recommendations.

---

## 🚀 Project Objectives

- Automate repetitive pipeline investigation tasks.
- Reduce manual troubleshooting effort.
- Identify recorded and potential root causes.
- Analyze historical incidents.
- Generate actionable recommendations.
- Improve pipeline reliability.
- Support multiple data engineering platforms.
- Reduce unnecessary LLM calls.
- Minimize AI hallucinations.
- Enable intelligent cross-platform investigation.
- Support human approval for sensitive operations.

---

## ✨ Current Features

- Interactive Streamlit chat interface.
- FastAPI backend.
- Local LLM integration using Ollama.
- LangChain integration.
- SQLite database for pipeline metadata.
- Historical incident storage.
- Pipeline identification.
- Pipeline context retrieval.
- Context-aware prompt generation.
- Standalone context-aware chat service.
- API execution-time monitoring.
- LLM processing-time monitoring.
- Pipeline status and error retrieval.
- Recorded root cause retrieval.
- AI-generated troubleshooting recommendations.

---

## 🏗️ Target System Architecture

The following architecture represents the planned end-to-end system.

```mermaid
flowchart TD
    U[Data Engineer] --> UI[Streamlit UI]
    UI --> API[FastAPI Backend]
    API --> R[Intent Router]

    R -->|Factual Question| D[Python and SQL Tools]
    R -->|Complex Investigation| S[LangGraph Supervisor]

    S --> SF[Snowflake Agent]
    S --> DBT[dbt Agent]
    S --> AF[Airflow Agent]
    S --> SP[PySpark Agent]

    SF --> MCP[MCP Tool Layer]
    DBT --> MCP
    AF --> MCP
    SP --> MCP

    MCP --> E[Evidence Collection]

    KB[(RAG Knowledge Base)] --> E
    IH[(Historical Incidents)] --> E

    E --> LLM[LLM Analysis]
    LLM --> V[Response Validation]

    D --> O[Final Response]
    V --> O

    O --> H[Human Approval for Sensitive Actions]
```

---

## 🧠 Agentic AI Architecture

The planned multi-agent architecture uses specialized agents to investigate issues across different data engineering platforms.

### Supervisor Agent

- Understand user intent.
- Identify the affected platform.
- Select appropriate diagnostic tools.
- Coordinate specialized agents.
- Collect and validate evidence.
- Generate consolidated troubleshooting reports.

### Snowflake Agent

- Analyze failed SQL queries.
- Investigate slow-running queries.
- Analyze query history.
- Monitor warehouse performance.
- Investigate data loading failures.
- Analyze credit consumption.
- Recommend SQL optimization.
- Investigate warehouse resource utilization.

### dbt Agent

- Analyze failed dbt models.
- Investigate failed data quality tests.
- Analyze incremental model issues.
- Investigate source freshness.
- Analyze model dependencies.
- Identify schema-related failures.
- Analyze `manifest.json`.
- Analyze `run_results.json`.
- Recommend transformation improvements.

### Airflow Agent

- Investigate failed DAGs.
- Analyze task execution logs.
- Identify failed tasks.
- Investigate retry failures.
- Analyze scheduler issues.
- Investigate long-running tasks.
- Identify dependency failures.
- Analyze pipeline execution delays.

### PySpark Agent

- Investigate driver and executor memory issues.
- Analyze OutOfMemoryError.
- Identify data skew.
- Analyze partition sizes.
- Investigate shuffle bottlenecks.
- Analyze failed stages and tasks.
- Analyze Spark event logs.
- Investigate streaming failures.
- Analyze checkpoint and watermark-related issues.

---

## ⚡ Hybrid Intelligence Architecture

Not every question requires an LLM.

DataOps AI is designed to use deterministic Python and SQL operations for factual questions and LLM-based analysis for complex investigations.

```mermaid
flowchart TD
    Q[User Question] --> I[Intent Identification]

    I -->|Factual Question| P[Python and SQL]
    I -->|Complex Question| A[Agentic AI]

    P --> DB[(Metadata Database)]
    A --> T[Diagnostic Tools]
    A --> R[RAG Knowledge Base]

    T --> L[LLM Analysis]
    R --> L

    DB --> V[Response Validation]
    L --> V

    V --> O[Final Answer]
```

| User Question | LLM Required |
|---|---|
| What is the pipeline status? | No |
| Show all failed pipelines | No |
| What error occurred? | No |
| What is the recorded root cause? | No |
| Show historical incidents | No |
| How can I optimize this Spark job? | Useful |
| Why is my pipeline running slowly? | Useful with diagnostic evidence |
| Investigate a cross-platform failure | Useful with diagnostic tools |

### Expected Benefits

- Faster factual responses.
- Reduced LLM processing overhead.
- Improved factual accuracy.
- Reduced hallucinations.
- Lower infrastructure requirements.
- More reliable troubleshooting.

---

## 🔍 Example End-to-End Investigation

Consider a production data pipeline:

```mermaid
flowchart LR
    A[Airflow] --> B[PySpark]
    B --> C[Snowflake]
    C --> D[dbt]
    D --> E[Business Dashboard]
```

### User Question

> Why is today's sales dashboard not updated?

### Example Agent Investigation

| Agent | Investigation | Example Finding |
|---|---|---|
| Airflow | DAG execution | DAG failed |
| PySpark | Data processing | Completed successfully |
| Snowflake | Data loading | Raw data available |
| dbt | Transformation | Model failed |
| Supervisor | Evidence analysis | Missing source column |

### Example Final Recommendation

- Root cause: dbt transformation failed because of a missing source column.
- Business impact: Sales reporting table was not updated.
- Recommended action: Investigate source schema changes and update the affected model.
- Preventive action: Implement schema validation and data contracts.

This is an illustrative scenario for the planned cross-platform investigation capability.

---

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python, SQL |
| Backend | FastAPI |
| Frontend | Streamlit |
| Local LLM | Ollama |
| LLM Models | Qwen, Llama |
| LLM Framework | LangChain |
| Agent Orchestration | LangGraph |
| Tool Integration | MCP |
| Data Warehouse | Snowflake |
| Data Transformation | dbt Core |
| Workflow Orchestration | Apache Airflow |
| Distributed Processing | PySpark |
| Metadata Database | SQLite |
| Vector Database | ChromaDB / FAISS |
| Embeddings | Sentence Transformers |
| Knowledge Retrieval | RAG |
| AI Observability | LangSmith / Langfuse |
| Monitoring | Python Logging |
| Containerization | Docker |
| Version Control | Git and GitHub |

The stack includes both implemented technologies and planned integrations.

---

## 📂 Project Structure

```text
dataops/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   ├── init_db.py
│   │   ├── seed_data.py
│   │   ├── seed_incidents.py
│   │   └── queries.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── pipeline_service.py
│       ├── prompt_service.py
│       └── chat_service.py
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   └── dataops.db
│
├── snowflake_test.py
├── requirements.txt
├── .gitignore
└── README.md
```

Some service modules are currently under local development and may not yet be available in the remote repository.

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/gautam2101/dataops.git
cd dataops
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify dependencies:

```bash
python -m pip check
```

### 5. Install Ollama

Download Ollama:

https://ollama.com/download

Install the model configured in the application.

```bash
ollama pull qwen3:4b
```

Alternatively, for model benchmarking:

```bash
ollama pull llama3
```

Check available models:

```bash
ollama list
```

The final LLM selection is currently under evaluation.

### 6. Initialize the Database

```bash
python -m app.database.init_db
```

Insert sample pipeline records:

```bash
python -m app.database.seed_data
```

Insert historical incidents:

```bash
python -m app.database.seed_incidents
```

Run the seed scripts only once on a fresh database to avoid duplicate records.

### 7. Start FastAPI Backend

```bash
python -m uvicorn app.main:app --reload --port 8000
```

API URL:

http://127.0.0.1:8000

Swagger Documentation:

http://127.0.0.1:8000/docs

### 8. Start Streamlit Frontend

Open another terminal and activate the virtual environment.

```bash
python -m streamlit run frontend/streamlit_app.py
```

Application URL:

http://localhost:8501

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/chat` | AI chat interface |
| GET | `/pipeline/{pipeline_name}` | Retrieve pipeline details |
| GET | `/pipelines/failed` | Retrieve failed pipelines |

### Example Request

```json
{
    "question": "Why did customer_etl fail?"
}
```

### Context-Aware Service Testing

```bash
python -c "from app.services.chat_service import process_chat; import json; print(json.dumps(process_chat('Why did customer_etl fail?'), indent=4))"
```

### Example Expected Response

```json
{
    "question": "Why did customer_etl fail?",
    "pipeline_name": "customer_etl",
    "context_available": true,
    "answer": "The pipeline failed with an OutOfMemoryError. The recorded root cause is insufficient executor memory. Investigate executor memory, partition sizes and data skew before changing Spark configurations."
}
```

The example uses synthetic incident data. It is not a verified production diagnosis.

The context-aware service is currently tested independently before integration with the main chat endpoint.

---

## 📊 LLM Performance Optimization

The project includes LLM performance monitoring to identify inference bottlenecks and improve response efficiency.

### Local CPU Benchmark

| Experiment | LLM Processing Time |
|---|---:|
| Qwen3 baseline | 291.71 seconds |
| LLM configuration optimization | 131.34 seconds |
| Prompt optimization | 106.06 seconds |

### Observed Results

- Approximately 63.6% reduction in measured LLM latency.
- Identified local LLM inference as the primary bottleneck.
- Reduced prompt size.
- Configured output token limits.
- Investigated unnecessary reasoning generation.
- Evaluated alternative local models.

### Current Challenges

- High CPU inference latency.
- Unnecessary reasoning text.
- Incomplete responses.
- Duplicate historical incident records.
- Incorrect troubleshooting recommendations in some responses.

The latency improvement does not yet represent a validated improvement in overall answer quality.

### Planned Optimizations

- Lightweight model benchmarking.
- Deterministic intent routing.
- Direct SQL and Python responses.
- Context deduplication.
- Prompt optimization.
- Response streaming.
- Request timeouts.
- Response validation.
- LLM evaluation.

---

## 📚 Retrieval-Augmented Generation (RAG)

The planned RAG knowledge base will contain:

- Historical pipeline incidents.
- Snowflake troubleshooting documentation.
- dbt documentation.
- Airflow troubleshooting guides.
- PySpark optimization techniques.
- Data engineering best practices.
- Standard operating procedures.
- Known errors and resolutions.

### RAG Architecture

```mermaid
flowchart TD
    D[Technical Documents and Incident History]
    D --> C[Document Chunking]
    C --> E[Embedding Model]
    E --> V[(Vector Database)]

    Q[User Question] --> R[Retriever]
    V --> R
    R --> CT[Relevant Context]
    CT --> L[LLM]
    L --> A[Grounded Response]
```

---

## 🔗 Model Context Protocol (MCP)

MCP integration is planned to provide a standardized interface between AI agents and external diagnostic tools.

### Planned MCP Tools

- Retrieve failed pipelines.
- Retrieve pipeline execution details.
- Retrieve historical incidents.
- Retrieve Snowflake query history.
- Retrieve Airflow DAG and task logs.
- Analyze dbt artifacts.
- Analyze Spark execution metrics.
- Search troubleshooting documentation.

MCP tools will initially support read-only diagnostic operations.

---

## 📈 Development Roadmap

### Phase 1 — Foundation

- [x] Project structure
- [x] Virtual environment
- [x] Dependency installation
- [x] Ollama integration
- [x] FastAPI backend
- [x] Streamlit frontend
- [x] GitHub repository

### Phase 2 — Metadata and Incident Management

- [x] SQLite database
- [x] Pipeline execution history
- [x] Historical incident storage
- [x] Failed pipeline retrieval
- [x] Pipeline identification
- [x] Context retrieval

### Phase 3 — Intelligent Troubleshooting

- [x] Prompt engineering
- [x] Standalone context-aware chat service
- [x] API timing logs
- [x] LLM processing-time monitoring
- [ ] LLM accuracy optimization
- [ ] LLM latency optimization
- [ ] Duplicate incident handling
- [ ] Context-aware API integration
- [ ] Hybrid intent routing
- [ ] Response validation

### Phase 4 — Data Platform Integration

- [ ] Snowflake connector
- [ ] Snowflake query diagnostics
- [ ] dbt artifact analysis
- [ ] dbt model diagnostics
- [ ] Airflow DAG diagnostics
- [ ] Airflow task log analysis
- [ ] PySpark event log analysis
- [ ] Spark performance diagnostics
- [ ] Streaming pipeline diagnostics

### Phase 5 — Agentic AI and RAG

- [ ] Document ingestion
- [ ] Embedding generation
- [ ] Vector database
- [ ] RAG knowledge base
- [ ] MCP server
- [ ] MCP diagnostic tools
- [ ] LangGraph supervisor
- [ ] Specialized diagnostic agents
- [ ] Multi-agent coordination
- [ ] Cross-platform root cause analysis
- [ ] Human-in-the-loop approval

### Phase 6 — Production Readiness

- [ ] LangSmith / Langfuse tracing
- [ ] LLM evaluation
- [ ] Hallucination detection
- [ ] Automated testing
- [ ] Exception handling improvements
- [ ] Authentication and authorization
- [ ] Docker deployment
- [ ] CI/CD integration
- [ ] Technical documentation

---

## 🔐 Security and Reliability

The following are planned security and reliability requirements:

- Secure credential management.
- Environment-based configuration.
- Read-only diagnostic access.
- Least-privilege permissions.
- Sensitive log redaction.
- Evidence-based recommendations.
- AI response validation.
- Human approval before production changes.
- Request timeout and retry handling.
- Error logging and monitoring.

Never commit credentials, API keys, environment files or sensitive production data to GitHub.

---

## 💡 Expected Business Impact

DataOps AI aims to provide:

- Reduced manual investigation effort.
- Faster root cause identification.
- Improved operational efficiency.
- Centralized pipeline troubleshooting.
- Better utilization of historical incidents.
- Reduced repetitive engineering tasks.
- Improved pipeline reliability.
- Evidence-based decision-making.
- Faster onboarding for Data Engineers.

Actual production time savings and business impact have not yet been measured.

---

## 🔮 Future Enhancements

- Databricks integration.
- BigQuery integration.
- AWS Glue and EMR integration.
- Kafka streaming diagnostics.
- Data quality monitoring.
- Automated incident reports.
- Intelligent alert prioritization.
- Proactive anomaly detection.
- Pipeline dependency analysis.
- Automated remediation with human approval.
- Cloud deployment.
- Enterprise DataOps dashboard.

---

## 👨‍💻 Author

**Gautam Kumar**

Senior Data Engineer | Agentic AI | Generative AI |
Cloud Data Engineering

Technical expertise:

- Python
- SQL
- PySpark
- Snowflake
- dbt
- Apache Airflow
- GCP, AWS and Azure
- Data Engineering
- Agentic AI
- RAG
- MCP

GitHub: https://github.com/gautam2101

---

## 📌 Project Status

🚧 Active Development

DataOps AI is currently a working local prototype with
ongoing development toward an intelligent, multi-agent
data engineering troubleshooting platform.

---

⭐ If you find this project useful, consider starring
the repository.
