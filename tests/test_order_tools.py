
import pytest

from app.order_tools import get_order_status


def test_valid_order_returns_status():
    result = get_order_status("ORD12345")

    assert result["success"] is True
    assert result["data"]["status"] == "Shipped"


def test_order_id_is_case_insensitive():
    result = get_order_status("ord12345")

    assert result["success"] is True


def test_invalid_order_id_returns_error():
    result = get_order_status("INVALID")

    assert result["success"] is False
    assert result["error"] == "INVALID_ORDER_ID"


def test_unknown_order_returns_error():
    result = get_order_status("ORD99999")

    assert result["success"] is False
    assert result["error"] == "ORDER_NOT_FOUND"


def test_missing_order_id_returns_error():
    result = get_order_status("")

    assert result["success"] is False
    assert result["error"] == "ORDER_ID_REQUIRED"


def test_whitespace_order_id_returns_error():
    result = get_order_status("   ")

    assert result["success"] is False
    assert result["error"] == "INVALID_ORDER_ID"
