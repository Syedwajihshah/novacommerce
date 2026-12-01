import argparse
import json
from math import isfinite
from time import perf_counter
import sys
from novacommerce.config import load_settings
from novacommerce.llm import LLMProvider, OpenAIProvider


def print_piece(piece: str) -> None:
    print(piece, end="", flush=True, file=sys.stderr)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ask NovaCommerce using supplied information."
    )

    parser.add_argument(
        "input_text",
        help="The policy, order details, and question."
    )

    parser.add_argument(
        "--stream",
        action="store_true",
        help="Show the response as it arrives.",
    )

    parser.add_argument(
        "--metrics",
        action="store_true",
        help="Show request status, timing, token usage, and estimated cost.",
        )

    parser.add_argument(
        "--input-usd-per-million",
        type=float
        )

    parser.add_argument(
        "--output-usd-per-million",
        type=float
        )

    args = parser.parse_args()

    for price in (args.input_usd_per_million, args.output_usd_per_million):
        if price is not None and (not isfinite(price) or price < 0):
            parser.error("Token prices must be finite and non-negative.")

    settings = load_settings()
    provider: LLMProvider = OpenAIProvider(settings)

    instructions = (
        "Use only the supplied policy and order details. "
        "If necessary information is missing, ask for it "
        "and set needs_more_information to true. "
        "Keep the answer brief."
    )

    input_tokens: int | None = None
    output_tokens: int | None = None

    def record_usage(input_count: int, output_count: int) -> None:
        nonlocal input_tokens, output_tokens
        input_tokens = input_count
        output_tokens = output_count

    first_text_at: float | None = None

    def measure_and_print(piece: str) -> None:
        nonlocal first_text_at
        if piece and first_text_at is None:
            first_text_at = perf_counter()
        print_piece(piece)


    def print_metrics(status: str) -> None:
        if not args.metrics:
            return

        finished_at = perf_counter()
        first_text_ms = (
            round((first_text_at - started_at) * 1000, 2)
            if first_text_at is not None
            else None
        )

        estimated_cost_usd = None
        if (
            input_tokens is not None
            and output_tokens is not None
            and args.input_usd_per_million is not None
            and args.output_usd_per_million is not None
        ):
            estimated_cost_usd = round(
                (
                    input_tokens * args.input_usd_per_million
                    + output_tokens * args.output_usd_per_million
                ) / 1_000_000,
                8,
            )

        if status == "failed" and first_text_at is not None:
            print(file=sys.stderr)

        metrics = {
            "status": status,
            "first_text_ms": first_text_ms,
            "total_ms": round((finished_at - started_at) * 1000, 2),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "estimated_cost_usd": estimated_cost_usd,
        }
        print(json.dumps(metrics), file=sys.stderr)

    started_at = perf_counter()

    try:
        if args.stream:
            answer = provider.generate_stream(
                instructions=instructions,
                input_text=args.input_text,
                on_delta=measure_and_print,
                on_usage=record_usage if args.metrics else None,
            )
            print(file=sys.stderr)
        else:
            answer = provider.generate(
                instructions=instructions,
                input_text=args.input_text,
            )



    except Exception:
        print_metrics("failed")
        raise
    else:
        print_metrics("completed")
        print(answer.model_dump_json(indent=2))
    finally:
        provider.close()


if __name__ == "__main__":
    main()