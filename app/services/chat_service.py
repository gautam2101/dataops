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
from app.services.pyspark_service import process_pyspark_question


logger = logging.getLogger(__name__)


# ==================================================
# 1. LLM configuration
# ==================================================

llm = ChatOllama(
    model="llama3:latest",
    temperature=0,
    num_predict=256,
    num_ctx=4096,
    keep_alive="30m"
)


# ==================================================
# 2. Platform handler registry
# ==================================================

PLATFORM_HANDLERS = {
    "snowflake": process_snowflake_question,
    "dbt": process_dbt_question,
    "airflow": process_airflow_question,
    "pyspark": process_pyspark_question
}


PLATFORM_NAMES = {
    "snowflake": "Snowflake",
    "dbt": "dbt",
    "airflow": "Airflow",
    "pyspark": "PySpark"
}


# ==================================================
# 3. Platform-specific error messages
# ==================================================

PLATFORM_ERROR_MESSAGES = {

    "snowflake": (
        "Unable to retrieve Snowflake data.\n\n"
        "Please verify:\n\n"
        "- Snowflake connectivity\n"
        "- Authentication configuration\n"
        "- Monitoring role permissions\n"
        "- Backend application logs"
    ),

    "dbt": (
        "Unable to retrieve dbt execution data.\n\n"
        "Please verify:\n\n"
        "- dbt artifact availability\n"
        "- run_results.json configuration\n"
        "- manifest.json configuration\n"
        "- File permissions\n"
        "- Backend application logs"
    ),

    "airflow": (
        "Unable to retrieve Airflow information.\n\n"
        "Please verify:\n\n"
        "- Airflow containers are running\n"
        "- Airflow webserver is accessible\n"
        "- Monitoring credentials are configured\n"
        "- Monitoring user has required permissions\n"
        "- Backend application logs"
    ),

    "pyspark": (
        "Unable to retrieve Spark execution data.\n\n"
        "Please verify:\n\n"
        "- Spark History Server is running\n"
        "- Spark History Server REST API is accessible\n"
        "- Spark event logging is enabled\n"
        "- Spark event logs are available\n"
        "- Backend application logs"
    )
}


# ==================================================
# 4. Standard response builder
# ==================================================

def build_chat_response(
    question,
    platform,
    intent,
    answer,
    response_source,
    start_time,
    pipeline_name=None,
    context_available=False,
    llm_time=0.0
):

    total_time = time.perf_counter() - start_time

    logger.info("Platform: %s", platform)
    logger.info("Intent: %s", intent)
    logger.info("Pipeline: %s", pipeline_name)
    logger.info("Response source: %s", response_source)
    logger.info("Processing time: %.4f", total_time)

    return {
        "question": question,
        "platform": platform,
        "intent": intent,
        "pipeline_name": pipeline_name,
        "context_available": context_available,
        "response_source": response_source,
        "answer": answer,
        "llm_processing_seconds": round(llm_time, 4),
        "total_processing_seconds": round(total_time, 4)
    }


# ==================================================
# 5. Common platform monitoring service
# ==================================================

def process_platform_question(
    question,
    platform,
    start_time
):

    handler = PLATFORM_HANDLERS[platform]

    platform_name = PLATFORM_NAMES[platform]

    try:

        result = handler(question)

        # ------------------------------------------
        # Unsupported monitoring request
        # ------------------------------------------

        if result is None:

            logger.warning(
                "Unsupported %s monitoring intent",
                platform_name
            )

            return build_chat_response(
                question=question,
                platform=platform,
                intent=f"{platform}_unsupported_request",
                answer=(
                    f"I could not identify a supported "
                    f"{platform_name} monitoring operation. "
                    "Please provide more details about "
                    "your investigation."
                ),
                response_source="routing_guardrail",
                start_time=start_time,
                context_available=False
            )

        # ------------------------------------------
        # PySpark read-only operation guardrail
        # ------------------------------------------

        if (
            platform == "pyspark"
            and result["intent"] == "pyspark_unsupported_operation"
        ):

            logger.warning(
                "Unsupported PySpark operational request"
            )

            return build_chat_response(
                question=question,
                platform=platform,
                intent=result["intent"],
                answer=result["answer"],
                response_source="routing_guardrail",
                start_time=start_time,
                context_available=False
            )

        # ------------------------------------------
        # Successful platform monitoring response
        # ------------------------------------------

        return build_chat_response(
            question=question,
            platform=platform,
            intent=result["intent"],
            answer=result["answer"],
            response_source=f"{platform}_tools",
            start_time=start_time,
            context_available=result.get(
                "context_available",
                False
            )
        )

    # ----------------------------------------------
    # Platform monitoring exception handling
    # ----------------------------------------------

    except Exception:

        logger.exception(
            "%s monitoring failed",
            platform_name
        )

        return build_chat_response(
            question=question,
            platform=platform,
            intent=f"{platform}_monitoring_error",
            answer=PLATFORM_ERROR_MESSAGES[platform],
            response_source=f"{platform}_error",
            start_time=start_time,
            context_available=False
        )


# ==================================================
# 6. Main chat processing service
# ==================================================

def process_chat(question: str):

    start_time = time.perf_counter()

    # ----------------------------------------------
    # Input validation
    # ----------------------------------------------

    if not isinstance(question, str) or not question.strip():

        return build_chat_response(
            question=question if isinstance(question, str) else "",
            platform=None,
            intent="invalid_request",
            answer="Please provide a valid question.",
            response_source="input_validation",
            start_time=start_time,
            context_available=False
        )

    question = question.strip()

    # ----------------------------------------------
    # Platform identification
    # ----------------------------------------------

    platform = identify_platform(question)

    # ----------------------------------------------
    # Snowflake query ID identification
    # ----------------------------------------------

    if platform is None and extract_query_id(question):

        platform = "snowflake"

    logger.info(
        "Detected platform: %s",
        platform
    )

    # ----------------------------------------------
    # Platform monitoring routing
    # ----------------------------------------------

    if platform in PLATFORM_HANDLERS:

        return process_platform_question(
            question=question,
            platform=platform,
            start_time=start_time
        )

    # ==============================================
    # 7. Existing SQLite pipeline identification
    # ==============================================

    intent = identify_intent(question)

    pipeline_name = identify_pipeline(question)

    logger.info("Intent: %s", intent)
    logger.info("Pipeline: %s", pipeline_name)

    context = None

    if pipeline_name:

        context = get_pipeline_context(
            pipeline_name
        )

    answer = None

    response_source = None

    llm_time = 0.0

    # ==============================================
    # 8. Recorded solution
    # ==============================================

    if intent == "recorded_solution":

        answer = generate_recommendation(
            context
        )

        response_source = "recommendation_service"

    # ==============================================
    # 9. Direct response
    # ==============================================

    else:

        answer = generate_direct_response(
            intent,
            context
        )

        if answer is not None:

            response_source = "direct_response"

    # ==============================================
    # 10. LLM fallback
    # ==============================================

    if answer is None:

        llm_start = time.perf_counter()

        try:

            messages = build_prompt(
                question,
                context
            )

            response = llm.invoke(
                messages
            )

            llm_time = (
                time.perf_counter() - llm_start
            )

            answer = response.content

            response_source = "llm"

        except Exception:

            llm_time = (
                time.perf_counter() - llm_start
            )

            logger.exception(
                "LLM response generation failed"
            )

            answer = (
                "Unable to generate an AI response.\n\n"
                "Please verify:\n\n"
                "- Ollama service is running\n"
                "- Required LLM model is available\n"
                "- Backend application logs"
            )

            response_source = "llm_error"

    # ==============================================
    # 11. Final response
    # ==============================================

    return build_chat_response(
        question=question,
        platform=platform,
        intent=intent,
        answer=answer,
        response_source=response_source,
        start_time=start_time,
        pipeline_name=pipeline_name,
        context_available=context is not None,
        llm_time=llm_time
    )