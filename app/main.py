
import logging
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_ollama import ChatOllama


from app.database.queries import (get_pipeline_by_name, get_failed_pipelines)

# 1. Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


# 2. Create FastAPI application
app = FastAPI(title="DataOps AI")


# 3. Connect FastAPI to the local Ollama model
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)


# 4. Define request schema
class ChatRequest(BaseModel):
    question: str


# 5. Health check endpoint
@app.get("/health")
def health():
    return {"status": "healthy"}

# 6. Get pipeline details from SQLite
@app.get("/pipeline/{pipeline_name}")
def get_pipeline_details(pipeline_name: str):

    pipeline = get_pipeline_by_name(pipeline_name)

    if pipeline is None:
        raise HTTPException(
            status_code=404,
            detail=f"Pipeline '{pipeline_name}' not found"
        )

    return pipeline

# 7. Get all failed pipelines
@app.get("/pipelines/failed")
def get_all_failed_pipelines():

    pipelines = get_failed_pipelines()

    return {
        "total_failed_pipelines": len(pipelines),
        "pipelines": pipelines
    }

# 8. Chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    # Start total API execution timer
    api_start = time.perf_counter()

    try:
        logger.info("Received chat request")

        # Start LLM execution timer
        llm_start = time.perf_counter()

        # Generate response using Ollama
        response = llm.invoke(request.question)

        # Calculate LLM processing time
        llm_time = time.perf_counter() - llm_start

        logger.info(
            "LLM processing completed in %.2f seconds",
            llm_time
        )

        # Calculate total API processing time
        api_time = time.perf_counter() - api_start

        logger.info(
            "Total API processing time: %.2f seconds",
            api_time
        )

        return {
            "question": request.question,
            "answer": response.content,
            "llm_processing_seconds": round(llm_time, 2),
            "api_processing_seconds": round(api_time, 2)
        }

    except Exception as exc:

        # Calculate API execution time in case of failure
        api_time = time.perf_counter() - api_start

        logger.exception(
            "Chat request failed after %.2f seconds",
            api_time
        )

        raise HTTPException(
            status_code=500,
            detail=f"LLM request failed: {exc}"
        )
