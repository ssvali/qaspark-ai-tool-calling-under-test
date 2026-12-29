
from types import SimpleNamespace

import pytest

from app import ai_agent


def make_tool_response(name, args):
    function_call = SimpleNamespace(
        name=name,
        args=args
    )

    return SimpleNamespace(
        function_calls=[function_call],
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(role="model")
            )
        ],
        text=None
    )


def test_ai_calls_correct_order_tool(monkeypatch):

    responses = [
        make_tool_response(
            "get_order_status",
            {"order_id": "ORD12345"}
        ),
        SimpleNamespace(
            text="Your order has been shipped."
        )
    ]

    calls = []

    def fake_generate_content(**kwargs):
        calls.append(kwargs)
        return responses.pop(0)

    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        fake_generate_content
    )

    result = ai_agent.ask_ai(
        "Where is my order ORD12345?"
    )

    assert result == "Your order has been shipped."
    assert len(calls) == 2


def test_ai_rejects_unapproved_tool(monkeypatch):

    response = make_tool_response(
        "delete_customer",
        {"order_id": "ORD12345"}
    )

    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        lambda **kwargs: response
    )

    with pytest.raises(ValueError, match="Unapproved tool"):
        ai_agent.ask_ai("Delete my customer record")


def test_ai_rejects_missing_arguments(monkeypatch):

    response = make_tool_response(
        "get_order_status",
        {}
    )

    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        lambda **kwargs: response
    )

    with pytest.raises(ValueError, match="Unexpected or missing"):
        ai_agent.ask_ai("Where is my order?")


def test_ai_rejects_unexpected_arguments(monkeypatch):

    response = make_tool_response(
        "get_order_status",
        {
            "order_id": "ORD12345",
            "customer_password": "unexpected"
        }
    )

    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        lambda **kwargs: response
    )

    with pytest.raises(ValueError, match="Unexpected or missing"):
        ai_agent.ask_ai("Where is my order?")


def test_ai_does_not_call_tool_when_not_needed(monkeypatch):

    response = SimpleNamespace(
        function_calls=[],
        text="Hello! How can I help?"
    )

    calls = []

    def fake_generate_content(**kwargs):
        calls.append(kwargs)
        return response

    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        fake_generate_content
    )

    result = ai_agent.ask_ai("Hello")

    assert result == "Hello! How can I help?"
    assert len(calls) == 1

def test_ai_rejects_wrong_order_id(monkeypatch):

    response = make_tool_response(
        "get_order_status",
        {"order_id": "ORD99999"}
    )
    
    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        lambda **kwargs: response
    )

    with pytest.raises(ValueError, match="Order ID mismatch"):
        ai_agent.ask_ai(
            "Where is my order ORD12345?"
        )


def test_ai_rejects_missing_order_id_in_question(monkeypatch):

    response = make_tool_response(
        "get_order_status",
        {"order_id": "ORD12345"}
    )

    monkeypatch.setattr(
        ai_agent.client.models,
        "generate_content",
        lambda **kwargs: response
    )

    with pytest.raises(
        ValueError,
        match="No explicit order ID"
    ):
        ai_agent.ask_ai("Where is my order?")
