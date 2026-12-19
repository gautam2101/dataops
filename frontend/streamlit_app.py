import os
import time

import requests
import streamlit as st


# ==================================================
# 1. Application configuration
# ==================================================

st.set_page_config(
    page_title="DataOps AI",
    page_icon="🤖",
    layout="wide"
)

API_URL = os.getenv(
    "DATAOPS_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


# ==================================================
# 2. Application header
# ==================================================

st.title("🤖 DataOps AI")

st.caption(
    "Intelligent Data Pipeline Troubleshooting Assistant"
)

st.markdown(
    "Monitor, investigate and troubleshoot data pipelines "
    "across multiple data engineering platforms."
)


# ==================================================
# 3. Session state
# ==================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ==================================================
# 4. Processing time formatter
# ==================================================

def format_time(seconds):

    if seconds is None:
        return "N/A"

    try:

        seconds = float(seconds)

        if seconds < 1:
            return f"{seconds * 1000:.2f} ms"

        if seconds < 60:
            return f"{seconds:.2f} sec"

        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60

        return (
            f"{minutes} min "
            f"{remaining_seconds:.2f} sec"
        )

    except (TypeError, ValueError):

        return "N/A"


# ==================================================
# 5. Backend health check
# ==================================================

def check_api():

    try:

        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        response.raise_for_status()

        data = response.json()

        return data.get("status") == "healthy"

    except (requests.RequestException, ValueError):

        return False


# ==================================================
# 6. Response metadata
# ==================================================

def display_metadata(data):

    if not data:
        return

    with st.expander("📊 Response Details"):

        col1, col2, col3 = st.columns(3)

        api_time = data.get(
            "api_processing_seconds",
            data.get("total_processing_seconds")
        )

        with col1:

            st.metric(
                "API Processing",
                format_time(api_time)
            )

        with col2:

            st.metric(
                "LLM Processing",
                format_time(
                    data.get("llm_processing_seconds")
                )
            )

        with col3:

            st.metric(
                "Client Response",
                format_time(
                    data.get("client_processing_seconds")
                )
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown(
                f"**Platform:** "
                f"{data.get('platform') or 'General'}"
            )

            st.markdown(
                f"**Intent:** "
                f"{data.get('intent') or 'N/A'}"
            )

            st.markdown(
                f"**Pipeline:** "
                f"{data.get('pipeline_name') or 'N/A'}"
            )

        with col2:

            st.markdown(
                f"**Response Source:** "
                f"{data.get('response_source') or 'N/A'}"
            )

            if data.get("context_available"):

                st.success("Context Available")

            else:

                st.info("Context Not Available")


# ==================================================
# 7. Backend availability
# ==================================================

api_connected = check_api()


# ==================================================
# 8. Sidebar
# ==================================================

with st.sidebar:

    st.header("DataOps AI")

    st.subheader("System Status")

    if api_connected:

        st.success("Backend API Connected")

    else:

        st.error("Backend API Disconnected")

    st.caption(
        "API connectivity does not confirm the health "
        "of individual data platforms."
    )

    if st.button(
        "Refresh System Status",
        use_container_width=True
    ):

        st.rerun()

    st.divider()

    st.subheader("Monitoring Capabilities")

    # ----------------------------------------------
    # SQLite pipeline monitoring
    # ----------------------------------------------

    with st.expander("📦 Pipeline Monitoring"):

        st.markdown(
            """
            - Pipeline execution status
            - Failed pipeline monitoring
            - Execution history
            - Historical incidents
            - Recorded root cause
            - Recorded solutions
            - Troubleshooting recommendations
            """
        )

        st.caption(
            "Source: SQLite operational database"
        )

    # ----------------------------------------------
    # Snowflake monitoring
    # ----------------------------------------------

    with st.expander("❄️ Snowflake Monitoring"):

        st.markdown(
            """
            - Query execution history
            - Failed query monitoring
            - Slow query analysis
            - Long-running queries
            - Query performance metrics
            - Query ID investigation
            - Troubleshooting recommendations
            """
        )

        st.caption(
            "Source: Snowflake ACCOUNT_USAGE"
        )

    # ----------------------------------------------
    # dbt monitoring
    # ----------------------------------------------

    with st.expander("🔄 dbt Monitoring"):

        st.markdown(
            """
            - Execution summary
            - Model execution status
            - Failed models
            - Failed tests
            - Execution warnings
            - Slow models
            - Model lineage
            - Execution details
            """
        )

        st.caption(
            "Source: dbt execution artifacts"
        )

    # ----------------------------------------------
    # Airflow monitoring
    # ----------------------------------------------

    with st.expander("🌬️ Airflow Monitoring"):

        st.markdown(
            """
            - Scheduler health
            - Metadata database health
            - DAG monitoring
            - DAG execution history
            - Failed DAG runs
            - Slow DAG runs
            - Task execution status
            - Task retries
            - Task logs
            - Root cause analysis
            - Troubleshooting recommendations
            """
        )

        st.caption(
            "Source: Airflow REST API"
        )

    # ----------------------------------------------
    # PySpark monitoring
    # ----------------------------------------------

    with st.expander("🔥 PySpark Monitoring"):

        st.markdown(
            """
            - Spark History Server health
            - Application monitoring
            - Job execution status
            - Failed job monitoring
            - Stage execution analysis
            - Task execution analysis
            - Executor metrics
            - Executor storage memory metrics
            - Shuffle read and write metrics
            - Memory and disk spill analysis
            - Potential data skew detection
            - Slow application monitoring
            - Error analysis
            - Root cause analysis
            - Troubleshooting recommendations
            """
        )

        st.caption(
            "Source: Spark History Server REST API"
        )

        st.caption(
            "Read-only historical monitoring. "
            "Integration testing pending."
        )

    # ----------------------------------------------
    # AI capabilities
    # ----------------------------------------------

    with st.expander("🧠 AI Capabilities"):

        st.markdown(
            """
            - Platform identification
            - Intent classification
            - Context-aware responses
            - Deterministic tool routing
            - Historical incident analysis
            - Rule-based root cause analysis
            - Troubleshooting recommendations
            - Local LLM fallback
            - Processing time monitoring
            """
        )

        st.caption(
            "LLM: Ollama — Llama 3"
        )

    st.divider()

    # ----------------------------------------------
    # Upcoming capabilities
    # ----------------------------------------------

    with st.expander("🚀 Upcoming Integrations"):

        st.markdown(
            """
            - Centralized log monitoring
            - Advanced root cause analysis
            - Historical performance analysis
            - Cross-platform investigation
            - RAG knowledge base
            - Vector database
            - MCP tool integration
            - LangGraph multi-agent orchestration
            - Authentication
            - Role-based access control
            - Security guardrails
            - Human approval workflow
            - Rate limiting
            - Load balancing
            - Docker application deployment
            - CI/CD integration
            - Production monitoring
            """
        )

    st.divider()

    # ----------------------------------------------
    # Clear chat history
    # ----------------------------------------------

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    st.caption(
        "DataOps AI | Development Environment"
    )


# ==================================================
# 9. Display conversation history
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_metadata(
                message.get("metadata")
            )


# ==================================================
# 10. Chat input
# ==================================================

question = st.chat_input(
    "Ask DataOps AI about your data pipelines...",
    disabled=not api_connected
)


# ==================================================
# 11. Process user request
# ==================================================

if question and question.strip():

    question = question.strip()

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message("user"):

        st.markdown(question)

    # ----------------------------------------------
    # Assistant response
    # ----------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "Investigating your request..."
        ):

            client_start_time = time.perf_counter()

            try:

                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "question": question
                    },
                    timeout=(5, 300)
                )

                response.raise_for_status()

                data = response.json()

                client_processing_time = (
                    time.perf_counter()
                    - client_start_time
                )

                data["client_processing_seconds"] = round(
                    client_processing_time,
                    4
                )

                answer = data.get("answer")

                if not isinstance(answer, str) or not answer.strip():

                    raise ValueError(
                        "Invalid answer returned by backend"
                    )

                # Display response

                st.markdown(answer)

                display_metadata(data)

                # Store conversation

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "metadata": data
                    }
                )

            # --------------------------------------
            # Request timeout
            # --------------------------------------

            except requests.exceptions.Timeout:

                error_message = (
                    "The request exceeded the allowed "
                    "processing time. Please retry later "
                    "or investigate backend performance."
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

            # --------------------------------------
            # Connection error
            # --------------------------------------

            except requests.exceptions.ConnectionError:

                error_message = (
                    "Unable to connect to the DataOps AI "
                    "backend. Verify that FastAPI is running."
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

            # --------------------------------------
            # HTTP and other request errors
            # --------------------------------------

            except requests.exceptions.RequestException:

                error_message = (
                    "The backend could not complete "
                    "the request. Check application logs."
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

            # --------------------------------------
            # Invalid response
            # --------------------------------------

            except ValueError:

                error_message = (
                    "The backend returned an invalid "
                    "response. Check the API response format."
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )