from dataclasses import dataclass
from unittest.mock import Mock

import pytest

from novacommerce.schemas import LLMAnswer
from novacommerce.tool_calling import ToolRequest, answer_with_tools
from novacommerce.tools.registry import ToolSpec, registered_tools, run_tool


@dataclass
class FakeProvider:
    decision: LLMAnswer | ToolRequest

    def start_tool_turn(
        self, instructions: str, input_text: str, tools: tuple[ToolSpec, ...]
    ) -> LLMAnswer | ToolRequest:
        return self.decision


def test_direct_answer_skips_tool_execution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    execute = Mock()
    monkeypatch.setattr("novacommerce.tool_calling.run_tool", execute)
    expected = LLMAnswer(
        answer="Dispatched means the order was sent.",
        needs_more_information=False,
    )

    answer = answer_with_tools(
        FakeProvider(expected), "", "What does dispatched mean?", registered_tools()
    )

    assert answer == expected
    execute.assert_not_called()


def test_tool_runs_once_and_result_uses_the_original_call_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    execute = Mock(wraps=run_tool)
    monkeypatch.setattr("novacommerce.tool_calling.run_tool", execute)
    expected = LLMAnswer(answer="The result is 37.5.", needs_more_information=False)
    submit_result = Mock(return_value=expected)
    arguments = '{"operation": "multiply", "left": 3, "right": 12.5}'
    request = ToolRequest(
        name="calculator",
        arguments=arguments,
        call_id="call_01",
        submit_result=submit_result,
    )

    answer = answer_with_tools(
        FakeProvider(request), "", "What is 3 × 12.5?", registered_tools()
    )

    assert answer == expected
    execute.assert_called_once_with("calculator", arguments)
    submit_result.assert_called_once_with("call_01", {"result": 37.5})


def test_registered_tool_outside_offered_list_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    execute = Mock()
    monkeypatch.setattr("novacommerce.tool_calling.run_tool", execute)
    expected = LLMAnswer(
        answer="The calculator is unavailable.",
        needs_more_information=False,
    )
    submit_result = Mock(return_value=expected)
    request = ToolRequest(
        name="calculator",
        arguments='{"operation": "add", "left": 1, "right": 2}',
        call_id="call_02",
        submit_result=submit_result,
    )
    offered_tools = tuple(
        tool for tool in registered_tools() if tool.name == "get_order_summary"
    )

    answer = answer_with_tools(
        FakeProvider(request), "", "What is 1 + 2?", offered_tools
    )

    assert answer == expected
    execute.assert_not_called()
    submit_result.assert_called_once_with(
        "call_02", {"error": "tool_not_available"}
    )