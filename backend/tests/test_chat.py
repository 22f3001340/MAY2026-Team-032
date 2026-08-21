import pytest
from unittest.mock import patch, MagicMock
from main import app
from fastapi.testclient import TestClient

def test_chat_endpoint(client):
    # Mock the external GenerativeModel to bypass actual LLM calls
    with patch('routers.chat.genai.GenerativeModel') as mock_genai_model:
        mock_model_instance = MagicMock()
        mock_chat_session = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Hello from mocked Gemini!"
        
        # Stub the Gemini chat session message response for deterministic evaluation
        mock_chat_session.send_message.return_value = mock_response
        mock_model_instance.start_chat.return_value = mock_chat_session
        mock_genai_model.return_value = mock_model_instance

        response = client.post("/api/chat", json={"message": "Hello"})
        # Validate successful integration and response structure through the API client
        assert response.status_code == 200
        assert response.json() == {"response": "Hello from mocked Gemini!"}
