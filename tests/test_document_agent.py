import json
import pytest

from unittest.mock import Mock

from part3_document_agent.agent import (
    DocumentAgent,
    AgentError
)

from part3_document_agent.calculator import calculate


PRICE = "The Starter plan costs RM20 per month."


def answer_response():

    return json.dumps({
        "action": "answer",
        "answer": "The Starter plan costs RM20 per month.",
        "evidence": PRICE
    })


def test_document_answer():

    ai = Mock(return_value=answer_response())
    agent = DocumentAgent(ai=ai)

    result = agent.ask("What is the Starter price?")

    assert "RM20" in result["answer"]
    assert result["tool_used"] is None
    assert result["source"] == "handbook.txt"


def test_conversation_memory():

    ai = Mock(return_value=answer_response())
    agent = DocumentAgent(ai=ai)

    agent.ask("What is the Starter price?")
    agent.ask("What was the price again?")

    second_prompt = ai.call_args.args[0]

    assert "What is the Starter price?" in second_prompt
    assert len(agent.history) == 2


def test_calculator_tool():

    ai = Mock(return_value=json.dumps({
        "action": "calculator",
        "operation": "multiply",
        "left": "20",
        "right": "3",
        "evidence": PRICE
    }))

    agent = DocumentAgent(ai=ai)

    result = agent.ask("Starter price for three months?")

    assert result["tool_used"] == "calculator"
    assert result["answer"] == "20 * 3 = 60"


def test_unknown_question():

    ai = Mock(return_value='{"action": "unknown"}')
    agent = DocumentAgent(ai=ai)

    result = agent.ask("Who is the company CEO?")

    assert "could not find" in result["answer"]


def test_fake_evidence():

    ai = Mock(return_value=json.dumps({
        "action": "answer",
        "answer": "The plan costs RM100.",
        "evidence": "The Starter plan costs RM100."
    }))

    agent = DocumentAgent(ai=ai)

    with pytest.raises(AgentError):
        agent.ask("What is the plan price?")


def test_invalid_response():

    agent = DocumentAgent(
        ai=Mock(return_value="Invalid JSON")
    )

    with pytest.raises(AgentError):
        agent.ask("What is the plan price?")


def test_api_failure():

    agent = DocumentAgent(
        ai=Mock(side_effect=TimeoutError())
    )

    with pytest.raises(AgentError):
        agent.ask("What is the plan price?")


def test_division_by_zero():

    with pytest.raises(ValueError):
        calculate("divide", "20", "0")