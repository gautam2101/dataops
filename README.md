# 🤖 DataOps AI — Intelligent Data Pipeline Troubleshooting Assistant

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B)
![Agentic AI](https://img.shields.io/badge/Agentic-AI-purple)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

## 📌 Project Overview

DataOps AI is an intelligent data pipeline troubleshooting assistant designed to help Data Engineers investigate pipeline failures, identify root causes, analyze historical incidents, and generate actionable recommendations.

The project combines implemented Data Engineering and Generative AI capabilities with planned Agentic AI, Retrieval-Augmented Generation (RAG), and Model Context Protocol (MCP) integrations. Its target scope includes:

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

## Features

| Platform | Implemented capabilities |
|---|---|
| SQLite | Pipeline run history, incident lookup, recorded recommendations |
| Snowflake | Query history and query diagnostics |
| dbt | Execution summaries and artifact-based monitoring |
| Airflow | DAG runs, task status, retries, task logs and rule-based RCA |
| PySpark | Application history, jobs, stages, tasks, executor metrics, shuffle metrics, slow applications and failure analysis |
| AI | Local Ollama-based fallback for supported contextual questions |

Monitoring requests use deterministic tools without unnecessary LLM calls. Unsupported operational requests are blocked by read-only routing guardrails. These guardrails are not a substitute for authentication or authorization.

## Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit]
    UI --> API[FastAPI]
    API --> R[Platform and intent routing]
    R --> S[Snowflake tools]
    R --> D[dbt artifact tools]
    R --> A[Airflow REST API]
    R --> P[Spark History Server REST API]
    R --> DB[SQLite incident context]
    DB --> L[Ollama fallback]
    P --> E[Spark event logs]
```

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
    I -->|Complex Question| A[Agentic AI - planned]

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

## Repository structure

Key paths (not an exhaustive repository listing):

```text
dataops/
├── app/
│   ├── main.py
│   └── services/
│       ├── chat_service.py
│       ├── platform_service.py
│       ├── pyspark_connection.py
│       ├── pyspark_tools.py
│       ├── pyspark_intent_service.py
│       └── pyspark_service.py
├── airflow/
│   └── dags/sample_etl_dags.py
├── spark/
│   ├── docker-compose.yaml
│   ├── conf/spark-defaults.conf
│   ├── jobs/sample_spark_jobs.py
│   └── event_logs/              # generated locally
├── frontend/streamlit_app.py
├── data/dataops.db
└── tests/
    ├── test_airflow_integration.py
    └── test_pyspark_integration.py
```

The original tree above shows the foundation; the additional tree shows key current integration paths. Remote repository synchronization has not been verified.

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

The current chat configuration uses Llama 3; Qwen3 remains available for benchmarking.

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

### Start Spark infrastructure

```powershell
New-Item -ItemType Directory -Force spark/event_logs | Out-Null
docker compose -f spark/docker-compose.yaml up -d
docker compose -f spark/docker-compose.yaml ps
```

Generate sample execution history if it does not already exist:

```powershell
$jobs = @('orders_etl','customer_etl','payment_etl','sales_etl','product_etl','inventory_etl')
foreach ($job in $jobs) {
    docker exec dataops-spark-runner /opt/spark/bin/spark-submit /opt/spark/jobs/sample_spark_jobs.py --job $job
    Write-Host "$job exit code: $LASTEXITCODE"
}
```

Customer and payment jobs intentionally fail. Allow the History Server to discover completed event logs, then verify:

```powershell
$apps = Invoke-RestMethod http://127.0.0.1:18080/api/v1/applications
$apps | Select-Object id,name
```

### Start backend

In the backend terminal, configure the existing credentials securely:

```powershell
$env:SPARK_HISTORY_URL='http://127.0.0.1:18080'
$env:AIRFLOW_BASE_URL='http://127.0.0.1:8080'
$env:AIRFLOW_USERNAME='dataops_monitor'
$secure = Read-Host 'Airflow password' -AsSecureString
$env:AIRFLOW_PASSWORD=[System.Net.NetworkCredential]::new('', $secure).Password
Remove-Variable secure
$secure = Read-Host 'Snowflake private key passphrase' -AsSecureString
$env:SNOWFLAKE_KEY_PASSPHRASE=[System.Net.NetworkCredential]::new('', $secure).Password
Remove-Variable secure
python -m uvicorn app.main:app --reload --port 8000
```

The existing Snowflake key configuration and Airflow user must already be provisioned. Environment variables are scoped to the terminal process.

### 7. Start FastAPI Backend (if not already running)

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

The context-aware service is integrated with the main chat endpoint. Full SQLite/LLM regression testing remains pending.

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

## Demonstrated troubleshooting scenarios

| Pipeline | Scenario | Outcome |
|---|---|---|
| orders_etl | Normal Spark processing | Success |
| customer_etl | NULL customer ID | Intentional failure; data quality RCA verified |
| payment_etl | Simulated payment exception | Intentional failure; RCA verified |
| sales_etl | Slow partition processing | Success |
| product_etl | Skewed join workload | Success; positive skew detection still unverified |
| inventory_etl | Shuffle-heavy aggregation | Success; shuffle metrics verified |

Example questions for documentation and manual testing (not hardcoded UI suggestions):

- Is Spark healthy?
- Why did customer_etl fail in Spark?
- Show Spark shuffle metrics for inventory_etl.
- Show latest dbt execution summary.
- Show recent Snowflake queries.
- Is Airflow healthy?

## Validation results

Recorded local results as of December 19, 2026:

| Test suite | Result |
|---|---|
| Spark sample executions | 6/6 expected outcomes |
| Spark History Server discovery | 6/6 applications |
| PySpark integration | 37/37 passed in two runs |
| Airflow integration | 29/29 passed at previous milestone; full regression after Spark changes pending confirmation |
| Streamlit smoke tests | 5/5 requests across four platforms |

The PySpark suite covers 19 direct test groups, 12 API cases, 3 guardrail cases and 3 cross-platform regression cases. The skew test returned zero analyzed stages, so passing the suite does not prove skew detection works.

Run tests in a separate activated terminal while the backend and platform services are running:

```powershell
$env:SPARK_HISTORY_URL='http://127.0.0.1:18080'
python tests/test_pyspark_integration.py
# Set AIRFLOW_BASE_URL, AIRFLOW_USERNAME and AIRFLOW_PASSWORD in this terminal too.
python tests/test_airflow_integration.py
```

Observed Streamlit API processing times: dbt 4.9 ms, Airflow health 32.5 ms, Spark slow applications 56.8 ms, Spark health 358.5 ms, Snowflake history 4.31 s. All five used zero LLM processing time. These are local observations, not production benchmarks or SLAs.

## Next phase: Centralized log management (planned)

Reuse existing platform tools to collect operational evidence into a common structured store.

```mermaid
flowchart TD
    S[Snowflake query history] --> C[Platform collectors]
    D[dbt artifacts] --> C
    A[Airflow task logs] --> C
    P[Spark execution evidence] --> C
    C --> N[Normalize and redact]
    N --> I[Incremental ingestion and deduplication]
    I --> DB[(Centralized SQLite log store)]
    DB --> Q[Search and correlation]
    Q --> API[FastAPI and assistant]
    SCH[Scheduled collection] --> C
```

Proposed common event fields: event ID, platform, pipeline name, source run ID, UTC event timestamp, ingestion timestamp, severity, status, error type, sanitized message, optional correlation ID and environment. Preserve source provenance and distinguish missing data from successful collection.

Planned implementation:

1. Common Pydantic schema and indexed SQLite repository.
2. Four collectors reusing existing read-only platform services.
3. Normalization, secret redaction and payload limits.
4. Stable event fingerprints, idempotent writes and per-source checkpoints with overlap for delayed records.
5. Search by platform, pipeline, time, severity and run ID.
6. Scheduled collection with retry, failure reporting and retention.
7. FastAPI and conversational search integration.
8. Automated tests for duplicate ingestion, redaction, missing data, delayed events and collector failures.

Estimated local implementation: 3–5 hours, subject to debugging and existing service availability. SQLite is selected for local resource efficiency; production storage may use PostgreSQL, OpenSearch or Loki depending on requirements. Airflow scheduling requires an explicit connectivity and credential design because it runs in Docker while the current backend runs on Windows.

Cross-platform correlation must use explicit lineage or shared correlation IDs. Matching pipeline names alone does not establish causality. Snowflake history may be delayed, dbt artifacts are snapshots, and Spark History Server exposes execution evidence rather than complete live driver logs.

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
- [x] Context-aware API integration
- [x] Hybrid intent routing
- [ ] Response validation

### Phase 4 — Data Platform Integration

- [x] Snowflake connector
- [x] Snowflake query diagnostics
- [x] dbt artifact analysis
- [x] dbt model diagnostics
- [x] Airflow DAG diagnostics
- [x] Airflow task log analysis
- [x] PySpark event log analysis
- [x] Spark performance diagnostics (shuffle and duration; positive skew detection pending)
- [ ] Streaming pipeline diagnostics

### Phase 4B — Centralized Log Management (next)

- [ ] Common event schema and indexed storage
- [ ] Platform collectors, redaction and deduplication
- [ ] Incremental collection and scheduling
- [ ] Search, correlation and API integration
- [ ] Automated tests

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
- [x] Automated testing for current integration scope; broader regression and load testing pending
- [ ] Exception handling improvements
- [ ] Authentication and authorization
- [ ] Docker application deployment
- [ ] Load balancing and scalability
- [ ] Rate limiting, TLS and audit logging
- [ ] CI/CD integration
- [ ] Technical documentation

---

## Security and limitations

- Local development only; Spark authentication and RPC TLS are not enabled in the current setup.
- Read-only source access and routing guardrails are implemented for tested cases; application-level authentication, RBAC, audit logging, rate limiting and TLS remain planned.
- Never commit `.env` files, private keys, generated event logs, sensitive database contents or raw test reports. Review `git status` and staged changes before pushing.
- Spark slow application classification uses a fixed 15-second threshold; pipeline-specific SLAs and outcome-aware reporting are planned.
- dbt artifact freshness, Snowflake data latency, multi-executor Spark validation and positive skew detection need further work.
- Full frontend, SQLite/LLM regression, load and security testing remain incomplete.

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

Last updated: December 19, 2026.

🚧 Active Development

DataOps AI is currently a working local prototype with
ongoing development toward an intelligent, multi-agent
data engineering troubleshooting platform.

---

⭐ If you find this project useful, consider starring
the repository.
