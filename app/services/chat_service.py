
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


logger = logging.getLogger(__name__)

llm = ChatOllama(
    model="llama3:latest",
    temperature=0,
    num_predict=256,
    num_ctx=4096,
    keep_alive="30m"
)


def process_chat(question: str):

    start_time = time.perf_counter()

    platform = identify_platform(question)

    # Snowflake query ID identification
    if platform is None and extract_query_id(question):
        platform = "snowflake"

    logger.info("Platform: %s", platform)

    # 1. Snowflake monitoring
    if platform == "snowflake":

        try:
            result = process_snowflake_question(question)

            if result is not None:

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

    # 2. Existing pipeline identification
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

    # 3. Recorded solution
    if intent == "recorded_solution":

        answer = generate_recommendation(context)
        response_source = "recommendation_service"

    # 4. Direct response
    else:

        answer = generate_direct_response(
            intent,
            context
        )

        if answer is not None:
            response_source = "direct_response"

    # 5. LLM fallback
    if answer is None:

        messages = build_prompt(question, context)

        llm_start = time.perf_counter()

        response = llm.invoke(messages)

        llm_time = time.perf_counter() - llm_start

        answer = response.content
        response_source = "llm"

    total_time = time.perf_counter() - start_time

    logger.info("Response source: %s", response_source)
    logger.info("Processing time: %.4f", total_time)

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
