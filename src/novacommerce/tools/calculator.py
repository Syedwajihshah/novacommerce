from math import isfinite
from operator import add, mul, sub, truediv
from typing import Literal

from pydantic import BaseModel, ConfigDict, FiniteFloat


class CalculatorArgs(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    operation: Literal["add", "subtract", "multiply", "divide"]
    left: FiniteFloat
    right: FiniteFloat


_CALCULATOR_OPERATIONS = {
    "add": add,
    "subtract": sub,
    "multiply": mul,
    "divide": truediv,
}


def calculate(args: CalculatorArgs) -> float:
    if args.operation == "divide" and args.right == 0:
        raise ValueError("Cannot divide by zero.")

    operation = _CALCULATOR_OPERATIONS[args.operation]
    result = operation(args.left, args.right)

    if not isfinite(result):
        raise ValueError("Calculation result is out of range.")

    return result