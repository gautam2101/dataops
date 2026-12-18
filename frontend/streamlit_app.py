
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

API_URL = "http://127.0.0.1:8000"


# ==================================================
# 2. Application title
# ==================================================

st.title("🤖 DataOps AI")

st.caption(
    "Intelligent Data Pipeline Troubleshooting Assistant"
)


# ==================================================
# 3. Initialize conversation history
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==================================================
# 4. Format execution time
# ==================================================

def format_time(seconds):

    if seconds is None:
        return "N/A"

    if seconds < 1:
        return f"{seconds * 1000:.2f} ms"

    return f"{seconds:.2f} s"


# ==================================================
# 5. Check FastAPI connectivity
# ==================================================

def check_api():

    try:

        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        return response.status_code == 200

    except requests.RequestException:
        return False


# ==================================================
# 6. Display response metadata
# ==================================================

def display_metadata(data):

    with st.expander(
        "Response details",
        expanded=False
    ):

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "API processing",
            format_time(
                data.get("api_processing_seconds")
            )
        )

        col2.metric(
            "LLM processing",
            format_time(
                data.get("llm_processing_seconds")
            )
        )

        col3.metric(
            "Client response time",
            format_time(
                data.get("client_processing_seconds")
            )
        )

        st.write(
            "Response source:",
            data.get("response_source", "Unknown")
        )

        st.write(
            "Detected platform:",
            data.get("platform") or "Not applicable"
        )

        st.write(
            "Detected intent:",
            data.get("intent", "Unknown")
        )

        st.write(
            "Pipeline:",
            data.get("pipeline_name") or "Not applicable"
        )

        st.write(
            "Context available:",
            data.get("context_available", False)
        )


# ==================================================
# 7. Sidebar
# ==================================================

with st.sidebar:

    st.header("System Status")

    api_connected = check_api()

    if api_connected:
        st.success("FastAPI connected")
    else:
        st.error("FastAPI disconnected")

    st.divider()

    st.subheader("Available capabilities")

    # ----------------------------------------------
    # Pipeline monitoring
    # ----------------------------------------------

    with st.expander(
        "🗄️ Pipeline Monitoring",
        expanded=False
    ):

        st.write("• Pipeline status")
        st.write("• Failed pipeline runs")
        st.write("• Recorded root cause")
        st.write("• Recorded recommendations")

        st.caption(
            "Source: Local incident database"
        )

    # ----------------------------------------------
    # Snowflake monitoring
    # ----------------------------------------------

    with st.expander(
        "❄️ Snowflake Monitoring",
        expanded=False
    ):

        st.write("• Query history")
        st.write("• Failed queries")
        st.write("• Slow queries")
        st.write("• Longest-running queries")
        st.write("• Query diagnostics")

        st.caption(
            "Source: Snowflake query history"
        )

    # ----------------------------------------------
    # dbt monitoring
    # ----------------------------------------------

    with st.expander(
        "🟠 dbt Monitoring",
        expanded=False
    ):

        st.write("• Latest execution summary")
        st.write("• Model execution details")
        st.write("• Failed models")
        st.write("• Failed data quality tests")
        st.write("• Execution warnings")
        st.write("• Slow model detection")
        st.write("• Model lineage")
        st.write("• Downstream impact analysis")
        st.write("• Troubleshooting recommendations")

        st.caption(
            "Source: Local dbt execution artifacts"
        )

        st.caption(
            "Integration testing pending"
        )

    # ----------------------------------------------
    # Airflow monitoring
    # ----------------------------------------------

    with st.expander(
        "🌬️ Airflow Monitoring",
        expanded=False
    ):

        st.write("• Airflow health monitoring")
        st.write("• DAG status monitoring")
        st.write("• DAG execution history")
        st.write("• Failed DAG detection")
        st.write("• Task-level monitoring")
        st.write("• Task retry analysis")
        st.write("• Slow DAG detection")
        st.write("• Failed task log analysis")
        st.write("• Rule-based root cause analysis")
        st.write("• Troubleshooting recommendations")

        st.caption(
            "Source: Airflow REST API"
        )

        st.caption(
            "Integration testing pending"
        )

    # ----------------------------------------------
    # AI capabilities
    # ----------------------------------------------

    with st.expander(
        "🤖 AI Capabilities",
        expanded=False
    ):

        st.write("• LLM-based analysis")
        st.write("• Platform identification")
        st.write("• Hybrid intent routing")
        st.write("• Rule-based diagnostics")
        st.write("• Context-based recommendations")

    st.divider()

    # ----------------------------------------------
    # Upcoming integrations
    # ----------------------------------------------

    with st.expander(
        "🚀 Upcoming Integrations",
        expanded=False
    ):

        st.write("⏳ PySpark")
        st.write("⏳ Advanced root cause analysis")
        st.write("⏳ Historical performance analysis")
        st.write("⏳ Cross-platform investigation")
        st.write("⏳ Centralized log monitoring")
        st.write("⏳ RAG and Vector Database")
        st.write("⏳ MCP")
        st.write("⏳ LangGraph Multi-Agent System")
        st.write("⏳ Authentication and authorization")
        st.write("⏳ Advanced security guardrails")
        st.write("⏳ Load balancing")
        st.write("⏳ CI/CD automation")

    st.divider()

    # ----------------------------------------------
    # Clear conversation
    # ----------------------------------------------

    if st.button(
        "Clear conversation",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.rerun()


# ==================================================
# 8. Display previous conversation
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if "metadata" in message:
            display_metadata(message["metadata"])


# ==================================================
# 9. Accept user input
# ==================================================

question = st.chat_input(
    "Ask about your data pipelines...",
    disabled=not api_connected
)


if question and question.strip():

    question = question.strip()

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # ==============================================
    # 10. Generate assistant response
    # ==============================================

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your question..."):

            start_time = time.perf_counter()

            try:

                response = requests.post(
                    f"{API_URL}/chat",
                    json={"question": question},
                    timeout=(5, 300)
                )

                response.raise_for_status()

                data = response.json()

                data["client_processing_seconds"] = round(
                    time.perf_counter() - start_time,
                    4
                )

                answer = data["answer"]

                st.markdown(answer)

                display_metadata(data)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "metadata": data
                })

            # --------------------------------------
            # Timeout handling
            # --------------------------------------

            except requests.exceptions.Timeout:

                st.error(
                    "Request timed out. Please try again."
                )

            # --------------------------------------
            # Connection error handling
            # --------------------------------------

            except requests.exceptions.ConnectionError:

                st.error(
                    "Unable to connect to FastAPI."
                )

            # --------------------------------------
            # API error handling
            # --------------------------------------

            except requests.exceptions.RequestException:

                st.error(
                    "API request failed. Check server logs."
                )

            # --------------------------------------
            # Invalid response handling
            # --------------------------------------

            except (ValueError, KeyError, TypeError):

                st.error(
                    "Unexpected response from the API."
                )
