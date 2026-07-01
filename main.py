from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


PROMPT_VERSION = "simple-json-v1"

SYSTEM_PROMPT = """
You are a concise chatbot for a REST API.
Answer the user's question directly.
Return only structured JSON that matches the ChatResponse schema.
Use a calm, helpful tone.
If the question is outside the bot's tiny built-in knowledge base, say what you can help with next.
""".strip()


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=1_000,
        examples=["What is JSON?"],
    )
    user_id: str | None = Field(default=None, max_length=80, examples=["demo-user"])


class ChatData(BaseModel):
    question: str
    answer: str
    intent: Literal[
        "greeting",
        "capabilities",
        "definition",
        "implementation",
        "unknown",
    ]
    confidence: float = Field(..., ge=0, le=1)
    follow_up_questions: list[str]


class ChatMeta(BaseModel):
    model: str
    prompt_version: str
    timestamp: str
    token_estimate: int
    user_id: str | None = None


class ChatResponse(BaseModel):
    status: Literal["success"]
    data: ChatData
    meta: ChatMeta


app = FastAPI(
    title="Structured JSON Chatbot",
    description="A simple FastAPI chatbot that answers user input with clean JSON.",
    version="1.0.0",
)


def estimate_tokens(text: str) -> int:
    return max(1, round(len(text.split()) * 1.3))


def classify_intent(message: str) -> tuple[str, float]:
    normalized = message.lower()

    if any(word in normalized for word in ("hello", "hi", "hey", "hola")):
        return "greeting", 0.95
    if "what can you do" in normalized or "help" in normalized:
        return "capabilities", 0.92
    if "json" in normalized:
        return "definition", 0.9
    if "api" in normalized or "fastapi" in normalized or "endpoint" in normalized:
        return "implementation", 0.88
    if message.strip().endswith("?"):
        return "unknown", 0.55
    return "unknown", 0.45


def build_answer(message: str, intent: str) -> str:
    if intent == "greeting":
        return "Hello. Ask me a question and I will answer with a structured JSON response."
    if intent == "capabilities":
        return (
            "I can answer simple questions, classify the intent, estimate confidence, "
            "and return everything in a predictable JSON schema."
        )
    if intent == "definition":
        return (
            "JSON is a lightweight data format made of objects, arrays, strings, numbers, "
            "booleans, and null values. APIs often use it because it is easy for programs "
            "to read and write."
        )
    if intent == "implementation":
        return (
            "This chatbot is exposed through a FastAPI REST endpoint. Send a POST request "
            "to /chat with a JSON body containing a message, and the API returns a typed "
            "JSON response."
        )
    return (
        "I do not have enough built-in knowledge to answer that fully yet. Try asking about "
        "JSON, FastAPI, REST APIs, or what this chatbot can do."
    )


def follow_ups_for(intent: str) -> list[str]:
    if intent == "greeting":
        return ["What can you do?", "What is JSON?"]
    if intent == "capabilities":
        return ["How do I call the /chat endpoint?", "What does the response schema include?"]
    if intent == "definition":
        return ["Why do APIs use JSON?", "Can you show a JSON example?"]
    if intent == "implementation":
        return ["How do I run the API?", "What request body should I send?"]
    return ["What is JSON?", "How does the FastAPI endpoint work?"]


def create_chat_response(request: ChatRequest) -> ChatResponse:
    question = request.message.strip()
    intent, confidence = classify_intent(question)
    answer = build_answer(question, intent)
    prompt_text = f"{SYSTEM_PROMPT}\n\nUser question: {question}"

    return ChatResponse(
        status="success",
        data=ChatData(
            question=question,
            answer=answer,
            intent=intent,
            confidence=confidence,
            follow_up_questions=follow_ups_for(intent),
        ),
        meta=ChatMeta(
            model="rules-based-chatbot",
            prompt_version=PROMPT_VERSION,
            timestamp=datetime.now(timezone.utc).isoformat(),
            token_estimate=estimate_tokens(prompt_text),
            user_id=request.user_id,
        ),
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be blank")

    return create_chat_response(request)
