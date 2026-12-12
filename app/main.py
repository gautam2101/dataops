
import logging
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.database.queries import (
    get_pipeline_by_name,
    get_failed_pipelines
)

from app.services.chat_service import process_chat


# 1. Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


# 2. Create FastAPI application
app = FastAPI(title="DataOps AI")


# 3. Define request schema
class ChatRequest(BaseModel):
    question: str


# 4. Health check endpoint
@app.get("/health")
def health():
    return {"status": "healthy"}


# 5. Get pipeline details from SQLite
@app.get("/pipeline/{pipeline_name}")
def get_pipeline_details(pipeline_name: str):

    pipeline = get_pipeline_by_name(pipeline_name)

    if pipeline is None:
        raise HTTPException(
            status_code=404,
            detail=f"Pipeline '{pipeline_name}' not found"
        )

    return pipeline


# 6. Get all failed pipelines
@app.get("/pipelines/failed")
def get_all_failed_pipelines():

    pipelines = get_failed_pipelines()

    return {
        "total_failed_pipelines": len(pipelines),
        "pipelines": pipelines
    }


# 7. Chat endpoint with hybrid routing
@app.post("/chat")
def chat(request: ChatRequest):

    api_start = time.perf_counter()

    # Validate question
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:

        logger.info("Received chat request")

        # Process question using hybrid routing
        result = process_chat(question)

        # Calculate total API processing time
        api_time = time.perf_counter() - api_start

        result["api_processing_seconds"] = round(
            api_time, 4
        )

        logger.info(
            "Detected intent: %s",
            result["intent"]
        )

        logger.info(
            "Response source: %s",
            result["response_source"]
        )

        logger.info(
            "LLM processing time: %.4f seconds",
            result["llm_processing_seconds"]
        )

        logger.info(
            "Total API processing time: %.4f seconds",
            api_time
        )

        return result

    except Exception:

        api_time = time.perf_counter() - api_start

        logger.exception(
            "Chat request failed after %.4f seconds",
            api_time
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process chat request"
        )
