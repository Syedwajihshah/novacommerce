import pytest
import novacommerce.llm as llm
from novacommerce.config import Settings
from novacommerce.schemas import LLMAnswer
from contextlib import nullcontext
from unittest.mock import MagicMock, Mock


def test_generate_returns_validated_answer(monkeypatch):
    expected = LLMAnswer(
        answer="Yes.",
        needs_more_information=False
    )
    client = Mock()
    client.responses.parse.return_value = Mock(
        status="completed",
        output_parsed=expected
    )
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))

    provider = llm.OpenAIProvider(
        Settings(api_key="test-key", model="test-model")
    )
    result = provider.generate(
        "Use the supplied information.",
        "Does this order qualify?"
    )

    assert isinstance(result, LLMAnswer)
    assert result == expected


def test_empty_input_does_not_call_api(monkeypatch):
    client = Mock()
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))

    provider = llm.OpenAIProvider(
        Settings(api_key="test-key", model="test-model")
    )

    with pytest.raises(ValueError, match="Input text must not be empty"):
        provider.generate("Use the supplied information.", "   ")

    client.responses.parse.assert_not_called()


def test_generate_stream_delivers_chunks_and_returns_answer(monkeypatch):
    expected = LLMAnswer(answer="Yes.", needs_more_information=False)
    stream = MagicMock()
    stream.__iter__.return_value = [
        Mock(type="response.output_text.delta", delta="Yes"),
        Mock(type="response.output_text.delta", delta="."),
        Mock(type="response.completed"),
    ]
    stream.get_final_response.return_value = Mock(
        status="completed",
        output_parsed=expected,
        usage=Mock(input_tokens=110, output_tokens=65),
    )

    client = Mock()
    client.responses.stream.return_value = nullcontext(stream)
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))

    provider = llm.OpenAIProvider(
        Settings(api_key="test-key", model="test-model")
    )
    chunks: list[str] = []
    usage_callback = Mock()

    answer = provider.generate_stream(
        instructions="Use the supplied information.",
        input_text="Does this order qualify?",
        on_delta=chunks.append,
        on_usage=usage_callback,
    )

    assert chunks == ["Yes", "."]
    assert answer == expected
    usage_callback.assert_called_once_with(110, 65)


def test_generate_stream_raises_when_connection_drops(monkeypatch):
    def interrupted_events():
        yield Mock(type="response.output_text.delta", delta="Your order")
        raise ConnectionError("Connection dropped")

    stream = MagicMock()
    stream.__iter__.return_value = interrupted_events()

    client = Mock()
    client.responses.stream.return_value = nullcontext(stream)
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))

    provider = llm.OpenAIProvider(
        Settings(api_key="test-key", model="test-model")
    )
    chunks: list[str] = []

    with pytest.raises(ConnectionError, match="Connection dropped"):
        provider.generate_stream(
            instructions="Use the supplied information.",
            input_text="Does this order qualify?",
            on_delta=chunks.append,
        )

    assert chunks == ["Your order"]
    stream.get_final_response.assert_not_called()



def test_generate_stream_retries_timeout_before_output(monkeypatch):
    expected = LLMAnswer(answer="Yes.", needs_more_information=False)
    first_stream = MagicMock()
    first_stream.__iter__.side_effect = llm.APITimeoutError(request=Mock())

    second_stream = MagicMock()
    second_stream.__iter__.return_value = iter([
        Mock(type="response.output_text.delta", delta="Yes."),
        Mock(type="response.completed"),
    ])
    second_stream.get_final_response.return_value = Mock(
        status="completed", output_parsed=expected
    )

    client = Mock()
    client.responses.stream.side_effect = [
        nullcontext(first_stream),
        nullcontext(second_stream),
    ]
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))
    pause = Mock()
    monkeypatch.setattr(llm, "sleep", pause)

    provider = llm.OpenAIProvider(Settings(api_key="test-key", model="test-model"))
    chunks: list[str] = []

    answer = provider.generate_stream("Use the policy.", "Refund?", chunks.append)

    assert answer == expected
    assert chunks == ["Yes."]
    assert client.responses.stream.call_count == 2
    pause.assert_called_once_with(0.25)


def test_generate_stream_stops_on_timeout_after_output(monkeypatch):
    def events():
        yield Mock(type="response.output_text.delta", delta="Yes")
        raise llm.APITimeoutError(request=Mock())

    stream = MagicMock()
    stream.__iter__.return_value = events()
    client = Mock()
    client.responses.stream.return_value = nullcontext(stream)
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))
    pause = Mock()
    monkeypatch.setattr(llm, "sleep", pause)

    provider = llm.OpenAIProvider(Settings(api_key="test-key", model="test-model"))
    chunks: list[str] = []

    with pytest.raises(RuntimeError, match="Stream interrupted"):
        provider.generate_stream("Use the policy.", "Refund?", chunks.append)

    assert chunks == ["Yes"]
    client.responses.stream.assert_called_once()
    pause.assert_not_called()


def test_generate_stream_stops_after_second_timeout(monkeypatch):
    client = Mock()
    client.responses.stream.side_effect = [
        llm.APITimeoutError(request=Mock()),
        llm.APITimeoutError(request=Mock()),
    ]
    monkeypatch.setattr(llm, "OpenAI", Mock(return_value=client))
    pause = Mock()
    monkeypatch.setattr(llm, "sleep", pause)

    provider = llm.OpenAIProvider(Settings(api_key="test-key", model="test-model"))
    on_delta = Mock()

    with pytest.raises(llm.APITimeoutError):
        provider.generate_stream("Use the policy.", "Refund?", on_delta)

    assert client.responses.stream.call_count == 2
    on_delta.assert_not_called()
    pause.assert_called_once_with(0.25)