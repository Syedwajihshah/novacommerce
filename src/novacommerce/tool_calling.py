from dataclasses import dataclass
from typing import Callable, Protocol

from novacommerce.schemas import LLMAnswer
from novacommerce.tools.registry import ToolResult, ToolSpec, run_tool


@dataclass(frozen=True)
class ToolRequest:
    name: str
    arguments: str
    call_id: str
    submit_result: Callable[[str, ToolResult], LLMAnswer]


class ToolCallingProvider(Protocol):
    def start_tool_turn(
        self,
        instructions: str,
        input_text: str,
        tools: tuple[ToolSpec, ...],
    ) -> LLMAnswer | ToolRequest:
        ...


def answer_with_tools(
    provider: ToolCallingProvider,
    instructions: str,
    input_text: str,
    tools: tuple[ToolSpec, ...],
) -> LLMAnswer:
    decision = provider.start_tool_turn(instructions, input_text, tools)

    if isinstance(decision, LLMAnswer):
        return decision

    if any(tool.name == decision.name for tool in tools):
        result = run_tool(decision.name, decision.arguments)
    else:
        result = {"error": "tool_not_available"}

    return decision.submit_result(decision.call_id, result)