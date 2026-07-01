# Structured JSON Chatbot

A small FastAPI chatbot that accepts user questions and returns clean, typed JSON.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Example Request

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What is JSON?","user_id":"demo-user"}'
```

## Example Response

```json
{
  "status": "success",
  "data": {
    "question": "What is JSON?",
    "answer": "JSON is a lightweight data format made of objects, arrays, strings, numbers, booleans, and null values. APIs often use it because it is easy for programs to read and write.",
    "intent": "definition",
    "confidence": 0.9,
    "follow_up_questions": [
      "Why do APIs use JSON?",
      "Can you show a JSON example?"
    ]
  },
  "meta": {
    "model": "rules-based-chatbot",
    "prompt_version": "simple-json-v1",
    "timestamp": "2026-07-01T00:00:00+00:00",
    "token_estimate": 42,
    "user_id": "demo-user"
  }
}
```

# simple_chat_bot
