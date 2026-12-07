from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ValidationError

from novacommerce.tools.calculator import CalculatorArgs, calculate
from novacommerce.tools.orders import OrderSummaryArgs, get_order_summary


ToolResult = dict[str, float] | dict[str, str]


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args_model: type[BaseModel]
    run_json: Callable[[str], ToolResult]


def _define_tool[Args: BaseModel](
    name: str,
    description: str,
    args_model: type[Args],
    handler: Callable[[Args], ToolResult],
) -> ToolSpec:
    def run_json(arguments: str) -> ToolResult:
        args = args_model.model_validate_json(arguments)
        return handler(args)

    return ToolSpec(name, description, args_model, run_json)


def _calculator_result(args: CalculatorArgs) -> ToolResult:
    try:
        return {"result": calculate(args)}
    except ValueError as error:
        return {"error": "calculation_error", "message": str(error)}


def _index_tools(*tools: ToolSpec) -> dict[str, ToolSpec]:
    registry = {tool.name: tool for tool in tools}
    if len(registry) != len(tools):
        raise ValueError("Tool names must be unique.")
    return registry


_TOOL_REGISTRY = _index_tools(
    _define_tool(
        name="calculator",
        description="Add, subtract, multiply, or divide two numbers.",
        args_model=CalculatorArgs,
        handler=_calculator_result,
    ),
    _define_tool(
        name="get_order_summary",
        description="Look up the status of a specific order by its order ID.",
        args_model=OrderSummaryArgs,
        handler=get_order_summary,
    ),
)


def registered_tools() -> tuple[ToolSpec, ...]:
    return tuple(_TOOL_REGISTRY.values())


def run_tool(name: str, arguments: str) -> ToolResult:
    tool = _TOOL_REGISTRY.get(name)
    if tool is None:
        return {"error": "unknown_tool"}

    try:
        return tool.run_json(arguments)
    except ValidationError:
        return {"error": "invalid_arguments"}