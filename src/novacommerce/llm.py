from json import dumps
from time import sleep
from typing import Callable, Protocol, cast

from openai import APITimeoutError, OpenAI
from openai.types.responses import (
    FunctionToolParam,
    ResponseInputItemParam,
    ResponseInputParam,
)

from novacommerce.config import Settings
from novacommerce.schemas import LLMAnswer
from novacommerce.tool_calling import ToolRequest
from novacommerce.tools.registry import ToolResult, ToolSpec

UsageCallback = Callable[[int, int], None]


class LLMProvider(Protocol):
    def generate(self, instructions: str, input_text: str) -> LLMAnswer:
        ...

    def generate_stream(
        self,
        instructions: str,
        input_text: str,
        on_delta: Callable[[str], None],
        on_usage: UsageCallback | None = None,
    ) -> LLMAnswer:
        ...

    def close(self) -> None:
        ...

class OpenAIProvider:
    def __init__(self, settings: Settings) -> None:
        self._model = settings.model
        self._client = OpenAI(
            api_key=settings.api_key,
            timeout=30,
            max_retries=0
        )

    def generate(self, instructions: str, input_text: str) -> LLMAnswer:
        if not input_text.strip():
            raise ValueError("Input text must not be empty.")

        response = self._client.responses.parse(
            model=self._model,
            instructions=instructions,
            input=input_text,
            text_format=LLMAnswer,
            max_output_tokens=1024,
            store=False
        )

        if response.status != "completed":
            raise RuntimeError(f"Model response was {response.status}.")

        answer = response.output_parsed
        if answer is None:
            raise RuntimeError("The model did not return a validated answer.")

        return answer


    def _generate_stream_once(
        self,
        instructions: str,
        input_text: str,
        on_delta: Callable[[str], None],
        on_usage: UsageCallback | None = None,
    ) -> LLMAnswer:
        if not input_text.strip():
            raise ValueError("Input text must not be empty.")

        with self._client.responses.stream(
            model=self._model,
            instructions=instructions,
            input=input_text,
            text_format=LLMAnswer,
            max_output_tokens=1024,
            store=False,
        ) as stream:
            for event in stream:
                if event.type == "response.output_text.delta":
                    on_delta(event.delta)
                elif event.type in ("response.failed", "response.incomplete", "error"):
                    raise RuntimeError(f"Stream ended with {event.type}.")

            response = stream.get_final_response()

        answer = response.output_parsed
        if response.status != "completed" or answer is None:
            raise RuntimeError("No complete, validated answer received.")

        if on_usage is not None and response.usage is not None:
            on_usage(response.usage.input_tokens, response.usage.output_tokens)

        return answer


    def generate_stream(
        self,
        instructions: str,
        input_text: str,
        on_delta: Callable[[str], None],
        on_usage: UsageCallback | None = None,
    ) -> LLMAnswer:
        output_started = False
        retry_available = True

        def forward_delta(delta: str) -> None:
            nonlocal output_started
            if delta:
                output_started = True
            on_delta(delta)

        while True:
            try:
                return self._generate_stream_once(
                    instructions, input_text, forward_delta, on_usage=on_usage
                )
            except APITimeoutError as exc:
                if output_started:
                    raise RuntimeError("Stream interrupted after partial output.") from exc
                if not retry_available:
                    raise
                retry_available = False
                sleep(0.25)

    def start_tool_turn(
        self,
        instructions: str,
        input_text: str,
        tools: tuple[ToolSpec, ...],
    ) -> LLMAnswer | ToolRequest:
        if not tools:
            return self.generate(instructions, input_text)
        if not input_text.strip():
            raise ValueError("Input text must not be empty.")

        openai_tools: list[FunctionToolParam] = [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.args_model.model_json_schema(),
                "strict": True,
            }
            for tool in tools
        ]
        history: ResponseInputParam = [{"role": "user", "content": input_text}]
        response = self._client.responses.create(
            model=self._model,
            instructions=instructions,
            input=history,
            tools=openai_tools,
            parallel_tool_calls=False,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "LLMAnswer",
                    "schema": LLMAnswer.model_json_schema(),
                    "strict": True,
                }
            },
            include=["reasoning.encrypted_content"],
            max_output_tokens=1024,
            store=False,
        )
        if response.status != "completed":
            raise RuntimeError(f"Model response was {response.status}.")

        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            for item in response.output:
                if item.type == "message" and item.phase != "commentary":
                    for part in item.content:
                        if part.type == "output_text":
                            return LLMAnswer.model_validate_json(part.text)
            raise RuntimeError("The model did not return a validated answer.")
        if len(calls) > 1:
            raise RuntimeError("Expected at most one tool call.")

        call = calls[0]
        history.extend(
            cast(ResponseInputItemParam, item.to_dict(mode="json"))
            for item in response.output
        )

        def submit_result(call_id: str, result: ToolResult) -> LLMAnswer:
            final_input: ResponseInputParam = [
                *history,
                {
                    "type": "function_call_output",
                    "call_id": call_id,
                    "output": dumps(result, allow_nan=False),
                },
            ]
            final = self._client.responses.parse(
                model=self._model,
                instructions=instructions,
                input=final_input,
                tools=openai_tools,
                tool_choice="none",
                text_format=LLMAnswer,
                max_output_tokens=1024,
                store=False,
            )
            answer = final.output_parsed
            if final.status != "completed" or answer is None:
                raise RuntimeError("No complete, validated answer received.")
            return answer

        return ToolRequest(
            name=call.name,
            arguments=call.arguments,
            call_id=call.call_id,
            submit_result=submit_result,
        )
    def close(self) -> None:
        self._client.close()
