from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_returns_structured_json() -> None:
    response = client.post(
        "/chat",
        json={"message": "What is JSON?", "user_id": "demo-user"},
    )

    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "success"
    assert body["data"]["question"] == "What is JSON?"
    assert body["data"]["intent"] == "definition"
    assert isinstance(body["data"]["follow_up_questions"], list)
    assert body["meta"]["model"] == "rules-based-chatbot"
    assert body["meta"]["prompt_version"] == "simple-json-v1"
    assert body["meta"]["user_id"] == "demo-user"


def test_chat_rejects_blank_message() -> None:
    response = client.post("/chat", json={"message": "   "})

    assert response.status_code == 400
    assert response.json()["detail"] == "message cannot be blank"
