import logging
import time

from langchain_ollama import ChatOllama

from app.services.pipeline_service import (
    identify_pipeline,
    get_pipeline_context
)

from app.services.prompt_service import build_prompt


logger = logging.getLogger(__name__)


# 1. Initialize the LLM
# llm = ChatOllama(
#     model="qwen3:4b",
#     temperature=0,
#     reasoning=False,
#     num_predict=512,
#     num_ctx=4096
# )

llm = ChatOllama(
    model="llama3:latest",
    temperature=0,
    num_predict=256,
    num_ctx=4096,
    keep_alive="30m"
)

# 2. Process user questions
def process_chat(question: str):

    start_time = time.perf_counter()

    # 3. Identify pipeline
    pipeline_name = identify_pipeline(question)

    logger.info("Identified pipeline: %s", pipeline_name)

    # 4. Retrieve pipeline context
    context = None

    if pipeline_name:
        context = get_pipeline_context(pipeline_name)

    # 5. Build the prompt
    messages = build_prompt(question, context)

    # 6. Invoke the LLM
    llm_start = time.perf_counter()

    response = llm.invoke(messages)

    llm_time = time.perf_counter() - llm_start

    # 7. Calculate total processing time
    total_time = time.perf_counter() - start_time

    # 8. Return structured response
    return {
        "question": question,
        "pipeline_name": pipeline_name,
        "context_available": context is not None,
        "answer": response.content,
        "llm_processing_seconds": round(llm_time, 2),
        "total_processing_seconds": round(total_time, 2)
    }