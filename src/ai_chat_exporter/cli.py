"""Command-line interface: ai-chat-exporter input.json -o output.md"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import estimate_tokens, load_messages, to_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-chat-exporter",
        description="Convert an exported AI chat (JSON) to Markdown and estimate tokens/cost locally.",
    )
    parser.add_argument("input", help="Path to the exported chat JSON file")
    parser.add_argument("-o", "--output", help="Markdown output path (default: print to stdout)")
    parser.add_argument("--title", default="AI Chat Export", help="Title for the Markdown document")
    parser.add_argument(
        "--price-per-1k-tokens",
        type=float,
        default=None,
        help="Optional price per 1,000 tokens, to estimate cost (your currency)",
    )
    args = parser.parse_args(argv)

    try:
        messages = load_messages(args.input)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not messages:
        print("Error: no messages found in that file.", file=sys.stderr)
        return 1

    markdown = to_markdown(messages, title=args.title)
    total_tokens = sum(estimate_tokens(m.content) for m in messages)

    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
        print(f"Wrote {args.output} ({len(messages)} messages, ~{total_tokens:,} estimated tokens)")
    else:
        print(markdown)

    if args.price_per_1k_tokens is not None:
        cost = total_tokens / 1000 * args.price_per_1k_tokens
        print(f"Estimated cost at {args.price_per_1k_tokens}/1k tokens: {cost:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
