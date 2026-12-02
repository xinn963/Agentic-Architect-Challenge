"""Offline tests for provider dispatch and the Groq HTTP adapter."""
from unittest.mock import Mock

import pytest
import requests

from shared import ai_client


def test_default_provider_is_gemini(monkeypatch):
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    gemini = Mock(return_value="gemini response")
    monkeypatch.setattr(ai_client, "ask_gemini", gemini)
    assert ai_client.ask_ai("hello") == "gemini response"
    gemini.assert_called_once_with("hello")


def test_explicit_gemini_provider(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    gemini = Mock(return_value="OK")
    groq = Mock()
    monkeypatch.setattr(ai_client, "ask_gemini", gemini)
    monkeypatch.setattr(ai_client, "ask_groq", groq)
    assert ai_client.ask_ai("hello") == "OK"
    gemini.assert_called_once_with("hello")
    groq.assert_not_called()


def test_groq_provider_dispatch(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "groq")
    groq = Mock(return_value="OK")
    gemini = Mock()
    monkeypatch.setattr(ai_client, "ask_groq", groq)
    monkeypatch.setattr(ai_client, "ask_gemini", gemini)
    assert ai_client.ask_ai("hello") == "OK"
    groq.assert_called_once_with("hello")
    gemini.assert_not_called()


def test_unknown_provider_rejected(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "unsupported")
    with pytest.raises(ValueError, match="Unsupported AI provider"):
        ai_client.ask_ai("hello")


def test_groq_missing_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    post = Mock()
    monkeypatch.setattr(ai_client.requests, "post", post)
    with pytest.raises(ValueError, match="GROQ_API_KEY is missing"):
        ai_client.ask_groq("hello")
    post.assert_not_called()


def test_groq_successful_response(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "dummy-test-key")
    monkeypatch.setenv("GROQ_MODEL", "openai/gpt-oss-20b")
    response = Mock()
    response.json.return_value = {
        "choices": [{"message": {"content": "OK"}}]
    }
    post = Mock(return_value=response)
    monkeypatch.setattr(ai_client.requests, "post", post)
    assert ai_client.ask_groq("hello") == "OK"
    response.raise_for_status.assert_called_once()
    assert post.call_args.args[0] == "https://api.groq.com/openai/v1/chat/completions"
    kwargs = post.call_args.kwargs
    assert kwargs["headers"]["Authorization"] == "Bearer dummy-test-key"
    assert kwargs["json"]["model"] == "openai/gpt-oss-20b"
    assert kwargs["json"]["messages"] == [{"role": "user", "content": "hello"}]
    assert kwargs["timeout"] == (5, 60)


def test_groq_http_error(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "dummy-test-key")
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("503")
    monkeypatch.setattr(ai_client.requests, "post", Mock(return_value=response))
    with pytest.raises(requests.HTTPError):
        ai_client.ask_groq("hello")
    response.json.assert_not_called()


def test_groq_empty_response(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "dummy-test-key")
    response = Mock()
    response.json.return_value = {"choices": [{"message": {"content": ""}}]}
    monkeypatch.setattr(ai_client.requests, "post", Mock(return_value=response))
    with pytest.raises(ValueError, match="Groq returned an empty response"):
        ai_client.ask_groq("hello")
