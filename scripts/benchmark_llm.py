import json
import os
import re
import subprocess
import sys

# Standard, uncached USD per million tokens, checked 2026-12-02.
MODELS = {
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6.1-terra": (1.00, 5.00),
    "gpt-6.1-sol": (2.00, 10.00),
    "gpt-6.2-sol": (2.00, 10.00),
    "gpt-6.2-astra": (8.00, 40.00),
}

POLICY = "Orders can be refunded within 30 days. "
CASES = (
    ("eligible", "The order is 10 days old.", "yes"),
    ("ineligible", "The order is 45 days old.", "no"),
    ("missing age", "The order age is unknown.", None),
)


def show(value: object, spec: str = "") -> str:
    return "—" if value is None else format(value, spec)


def print_row(row: tuple[object, ...]) -> None:
    layout = "{:<14} {:<11} {:<10} {:<5} {:>9} {:>9} {:>6} {:>7} {:>11} {:>9}"
    print(layout.format(*(show(value) for value in row)), flush=True)


def main() -> None:
    print_row((
        "Model", "Case", "Status", "Check", "First ms", "Total ms",
        "In tok", "Out tok", "Est. USD", "Out tok/s",
    ))

    for model, (input_price, output_price) in MODELS.items():
        for name, details, expected in CASES:
            prompt = (
                POLICY + details
                + " Does it qualify? Start with Yes or No if you have enough information."
            )
            result = subprocess.run(
                [
                    sys.executable, "-m", "novacommerce.cli",
                    "--stream", "--metrics",
                    "--input-usd-per-million", str(input_price),
                    "--output-usd-per-million", str(output_price),
                    prompt,
                ],
                env={**os.environ, "OPENAI_MODEL": model},
                capture_output=True,
                text=True,
                check=False,
            )

            metrics = {}
            for line in reversed(result.stderr.splitlines()):
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(entry, dict) and {"status", "total_ms"} <= entry.keys():
                    metrics = entry
                    break

            status = "failed"
            check = "—"
            if result.returncode == 0 and metrics.get("status") == "completed":
                answer = json.loads(result.stdout)
                status = "completed"
                if expected is None:
                    passed = answer["needs_more_information"] is True
                else:
                    passed = answer["needs_more_information"] is False and bool(
                        re.match(rf"^{expected}\b", answer["answer"].strip(), re.IGNORECASE)
                    )
                check = "pass" if passed else "fail"

            total_ms = metrics.get("total_ms")
            output_tokens = metrics.get("output_tokens")
            tokens_per_second = None
            if total_ms and output_tokens is not None:
                tokens_per_second = round(output_tokens * 1000 / total_ms, 1)

            print_row((
                model,
                name,
                status,
                check,
                show(metrics.get("first_text_ms"), ".2f"),
                show(total_ms, ".2f"),
                metrics.get("input_tokens"),
                output_tokens,
                show(metrics.get("estimated_cost_usd"), ".8f"),
                show(tokens_per_second, ".1f"),
            ))


if __name__ == "__main__":
    main()