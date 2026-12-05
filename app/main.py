
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_ollama import ChatOllama

app = FastAPI(title="DataOps AI")

# Connect FastAPI to the local Ollama model
llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)


class ChatRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat")
def chat(request: ChatRequest):
    try:
        response = llm.invoke(request.question)

        return {
            "question": request.question,
            "answer": response.content
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"LLM request failed: {exc}"
        )
