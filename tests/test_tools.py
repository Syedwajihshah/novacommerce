from json import dumps

import pytest

from novacommerce.tools.registry import run_tool


@pytest.mark.parametrize(
    ("operation", "expected"),
    [
        ("add", 12.0),
        ("subtract", 8.0),
        ("multiply", 20.0),
        ("divide", 5.0),
    ],
)
def test_calculator_operations(operation: str, expected: float) -> None:
    arguments = dumps({"operation": operation, "left": 10, "right": 2})

    assert run_tool("calculator", arguments) == {"result": expected}


def test_division_by_zero_returns_an_error() -> None:
    arguments = '{"operation": "divide", "left": 10, "right": 0}'

    assert run_tool("calculator", arguments)["error"] == "calculation_error"


def test_order_lookup_finds_existing_order() -> None:
    assert run_tool("get_order_summary", '{"order_id": "NC-1042"}') == {
        "order_id": "NC-1042",
        "status": "dispatched",
    }


def test_order_lookup_reports_missing_order() -> None:
    assert run_tool("get_order_summary", '{"order_id": "NC-9999"}') == {
        "error": "order_not_found",
    }


@pytest.mark.parametrize(
    ("tool_name", "arguments"),
    [
        ("calculator", '{"operation": "add", "left": "10", "right": 2}'),
        ("calculator", '{"operation": "power", "left": 10, "right": 2}'),
        ("get_order_summary", '{"order_id": 1042}'),
        ("get_order_summary", '{"order_id": "NC-1042", "extra": true}'),
        ("get_order_summary", '{"order_id":'),
        ("get_order_summary", "{}"),
    ],
)
def test_invalid_tool_arguments_are_rejected(
    tool_name: str, arguments: str
) -> None:
    assert run_tool(tool_name, arguments) == {"error": "invalid_arguments"}


def test_unknown_tool_is_rejected() -> None:
    assert run_tool("unknown", "{}") == {"error": "unknown_tool"}