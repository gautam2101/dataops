
import logging
import time

from langchain_ollama import ChatOllama

from app.services.pipeline_service import (
    identify_pipeline,
    get_pipeline_context
)

from app.services.intent_service import identify_intent
from app.services.response_service import generate_direct_response
from app.services.recommendation_service import generate_recommendation
from app.services.prompt_service import build_prompt

from app.services.platform_service import identify_platform
from app.services.snowflake_intent_service import extract_query_id
from app.services.snowflake_service import process_snowflake_question

from app.services.dbt_service import process_dbt_question
from app.services.airflow_service import process_airflow_question


logger = logging.getLogger(__name__)


# ==================================================
# LLM configuration
# ==================================================

llm = ChatOllama(
    model="llama3:latest",
    temperature=0,
    num_predict=256,
    num_ctx=4096,
    keep_alive="30m"
)


def process_chat(question: str):

    start_time = time.perf_counter()

    # Identify platform
    platform = identify_platform(question)

    # Snowflake query ID identification
    if platform is None and extract_query_id(question):
        platform = "snowflake"

    logger.info("Platform: %s", platform)


    # ==========================================
    # AIRFLOW PLATFORM INTEGRATION
    # ==========================================

    if platform == "airflow":

        try:

            result = process_airflow_question(question)

            # Unsupported request guardrail
            if result is None:

                logger.warning("Unsupported Airflow intent")

                return {
                    "question": question,
                    "platform": platform,
                    "intent": "airflow_unsupported_request",
                    "pipeline_name": None,
                    "context_available": False,
                    "response_source": "routing_guardrail",
                    "answer": (
                        "I could not identify a supported "
                        "Airflow monitoring operation.\n\n"
                        "Please try:\n\n"
                        "- Is Airflow healthy?\n"
                        "- Show all Airflow DAGs\n"
                        "- Show failed Airflow pipelines\n"
                        "- Show recent Airflow DAG runs\n"
                        "- Show slow Airflow pipelines\n"
                        "- Why did customer_etl fail in Airflow?\n"
                        "- Show Airflow task logs for customer_etl"
                    ),
                    "llm_processing_seconds": 0.0,
                    "total_processing_seconds": round(
                        time.perf_counter() - start_time, 4
                    )
                }

            # Successful Airflow response
            return {
                "question": question,
                "platform": platform,
                "intent": result["intent"],
                "pipeline_name": None,
                "context_available": result["context_available"],
                "response_source": "airflow_tools",
                "answer": result["answer"],
                "llm_processing_seconds": 0.0,
                "total_processing_seconds": round(
                    time.perf_counter() - start_time, 4
                )
            }

        except Exception:

            logger.exception("Airflow monitoring failed")

            return {
                "question": question,
                "platform": platform,
                "intent": "airflow_monitoring_error",
                "pipeline_name": None,
                "context_available": False,
                "response_source": "airflow_error",
                "answer": (
                    "Unable to retrieve Airflow information.\n\n"
                    "Please verify:\n\n"
                    "- Airflow containers are running\n"
                    "- Airflow webserver is accessible\n"
                    "- Monitoring credentials are configured\n"
                    "- Monitoring user has required permissions\n"
                    "- Backend application logs"
                ),
                "llm_processing_seconds": 0.0,
                "total_processing_seconds": round(
                    time.perf_counter() - start_time, 4
                )
            }


    # ==============================================
    # 1. dbt monitoring
    # ==============================================

    if platform == "dbt":

        try:

            result = process_dbt_question(question)

            # Routing guardrail
            if result is None:

                logger.warning("Unsupported dbt intent")

                return {
                    "question": question,
                    "platform": platform,
                    "intent": "dbt_unsupported_request",
                    "pipeline_name": None,
                    "context_available": False,
                    "response_source": "routing_guardrail",
                    "answer": (
                        "I could not identify a supported "
                        "dbt monitoring operation.\n\n"
                        "Please try one of these questions:\n\n"
                        "- Show latest dbt execution summary\n"
                        "- Show failed dbt models\n"
                        "- Show failed dbt tests\n"
                        "- Show dbt warnings\n"
                        "- Show slow dbt models\n"
                        "- Show lineage of dbt model stg_orders\n"
                        "- Show dbt execution details"
                    ),
                    "llm_processing_seconds": 0.0,
                    "total_processing_seconds": round(
                        time.perf_counter() - start_time, 4
                    )
                }

            # Return dbt tool response
            return {
                "question": question,
                "platform": platform,
                "intent": result["intent"],
                "pipeline_name": None,
                "context_available": result["context_available"],
                "response_source": "dbt_tools",
                "answer": result["answer"],
                "llm_processing_seconds": 0.0,
                "total_processing_seconds": round(
                    time.perf_counter() - start_time, 4
                )
            }

        except Exception:

            logger.exception("dbt monitoring failed")

            return {
                "question": question,
                "platform": platform,
                "intent": "dbt_monitoring_error",
                "pipeline_name": None,
                "context_available": False,
                "response_source": "dbt_error",
                "answer": (
                    "Unable to retrieve dbt execution data. "
                    "Check artifact availability, file "
                    "permissions and application logs."
                ),
                "llm_processing_seconds": 0.0,
                "total_processing_seconds": round(
                    time.perf_counter() - start_time, 4
                )
            }

    # ==============================================
    # 2. Snowflake monitoring
    # ==============================================

    if platform == "snowflake":

        try:

            result = process_snowflake_question(question)

            # Routing guardrail
            if result is None:

                logger.warning(
                    "Unsupported Snowflake intent"
                )

                return {
                    "question": question,
                    "platform": platform,
                    "intent": "snowflake_unsupported_request",
                    "pipeline_name": None,
                    "context_available": False,
                    "response_source": "routing_guardrail",
                    "answer": (
                        "I could not identify a supported "
                        "Snowflake monitoring operation.\n\n"
                        "Please try one of these questions:\n\n"
                        "- Show recent Snowflake queries\n"
                        "- Show failed Snowflake queries\n"
                        "- Show slow Snowflake queries\n"
                        "- Show longest Snowflake queries\n"
                        "- Analyze a specific Snowflake query ID"
                    ),
                    "llm_processing_seconds": 0.0,
                    "total_processing_seconds": round(
                        time.perf_counter() - start_time, 4
                    )
                }

            # Return Snowflake tool response
            return {
                "question": question,
                "platform": platform,
                "intent": result["intent"],
                "pipeline_name": None,
                "context_available": result["context_available"],
                "response_source": "snowflake_tools",
                "answer": result["answer"],
                "llm_processing_seconds": 0.0,
                "total_processing_seconds": round(
                    time.perf_counter() - start_time, 4
                )
            }

        except Exception:

            logger.exception("Snowflake monitoring failed")

            return {
                "question": question,
                "platform": platform,
                "intent": "snowflake_monitoring_error",
                "pipeline_name": None,
                "context_available": False,
                "response_source": "snowflake_error",
                "answer": (
                    "Unable to retrieve Snowflake data. "
                    "Check authentication, permissions "
                    "and application logs."
                ),
                "llm_processing_seconds": 0.0,
                "total_processing_seconds": round(
                    time.perf_counter() - start_time, 4
                )
            }

    # ==============================================
    # 3. Existing pipeline identification
    # ==============================================

    intent = identify_intent(question)
    pipeline_name = identify_pipeline(question)

    logger.info("Intent: %s", intent)
    logger.info("Pipeline: %s", pipeline_name)

    context = None

    if pipeline_name:
        context = get_pipeline_context(pipeline_name)

    answer = None
    response_source = None
    llm_time = 0.0

    # ==============================================
    # 4. Recorded solution
    # ==============================================

    if intent == "recorded_solution":

        answer = generate_recommendation(context)
        response_source = "recommendation_service"

    # ==============================================
    # 5. Direct response
    # ==============================================

    else:

        answer = generate_direct_response(
            intent,
            context
        )

        if answer is not None:
            response_source = "direct_response"

    # ==============================================
    # 6. LLM fallback
    # ==============================================

    if answer is None:

        messages = build_prompt(question, context)

        llm_start = time.perf_counter()

        response = llm.invoke(messages)

        llm_time = time.perf_counter() - llm_start

        answer = response.content
        response_source = "llm"

    # ==============================================
    # 7. Processing time
    # ==============================================

    total_time = time.perf_counter() - start_time

    logger.info("Response source: %s", response_source)
    logger.info("Processing time: %.4f", total_time)

    # ==============================================
    # 8. Final response
    # ==============================================

    return {
        "question": question,
        "platform": platform,
        "intent": intent,
        "pipeline_name": pipeline_name,
        "context_available": context is not None,
        "response_source": response_source,
        "answer": answer,
        "llm_processing_seconds": round(llm_time, 4),
        "total_processing_seconds": round(total_time, 4)
    }
