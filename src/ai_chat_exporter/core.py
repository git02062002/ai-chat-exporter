"""Core conversion logic. Everything runs locally; no data leaves the machine."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Message:
    role: str
    content: str


def _content_to_text(content: Any) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                # Common shapes: {"type": "text", "text": "..."} or {"parts": [...]}
                if isinstance(item.get("text"), str):
                    parts.append(item["text"])
                elif isinstance(item.get("parts"), list):
                    parts.append(_content_to_text(item["parts"]))
        return "\n".join(p for p in parts if p)
    if isinstance(content, dict):
        if isinstance(content.get("parts"), list):
            return _content_to_text(content["parts"])
        if isinstance(content.get("text"), str):
            return content["text"]
    return str(content)


def _message_from_dict(item: dict[str, Any]) -> Message | None:
    role = item.get("role") or item.get("author", {}).get("role") if isinstance(item.get("author"), dict) else item.get("role")
    content = item.get("content", item.get("text", ""))
    text = _content_to_text(content).strip()
    if not text:
        return None
    return Message(role=str(role or "message"), content=text)


def load_messages(path: str | Path) -> list[Message]:
    """Load messages from common AI chat export JSON shapes.

    Supported:
    - [{"role": "user", "content": "..."}, ...]
    - {"messages": [...]} or {"chat_messages": [...]}
    - ChatGPT-style {"mapping": {id: {"message": {...}}, ...}}
    - A list of conversations; the first conversation is used.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return parse_messages(data)


def parse_messages(data: Any) -> list[Message]:
    if isinstance(data, list):
        # A list of conversations (each with mapping/messages): use the first.
        if data and isinstance(data[0], dict) and ("mapping" in data[0] or "messages" in data[0]):
            return parse_messages(data[0])
        messages = [_message_from_dict(i) for i in data if isinstance(i, dict)]
        return [m for m in messages if m]

    if isinstance(data, dict):
        for key in ("messages", "chat_messages", "conversation"):
            if isinstance(data.get(key), list):
                return parse_messages(data[key])
        mapping = data.get("mapping")
        if isinstance(mapping, dict):
            nodes = [n for n in mapping.values() if isinstance(n, dict)]
            nodes.sort(key=lambda n: (n.get("message") or {}).get("create_time") or 0)
            messages = []
            for node in nodes:
                msg = node.get("message")
                if isinstance(msg, dict):
                    parsed = _message_from_dict(msg)
                    if parsed:
                        messages.append(parsed)
            return messages
        single = _message_from_dict(data)
        return [single] if single else []

    raise ValueError("Unsupported chat export format")


def estimate_tokens(text: str) -> int:
    """Rough local token estimate (~4 characters per token for English text).

    This is an approximation for planning, not a billing-accurate count.
    """
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 4))


def to_markdown(messages: list[Message], title: str = "AI Chat Export") -> str:
    lines = [f"# {title}", ""]
    total_tokens = 0
    for message in messages:
        heading = message.role.strip().capitalize() or "Message"
        lines.append(f"## {heading}")
        lines.append("")
        lines.append(message.content)
        lines.append("")
        total_tokens += estimate_tokens(message.content)
    lines.append("---")
    lines.append("")
    lines.append(f"_Messages: {len(messages)} · Estimated tokens: ~{total_tokens:,}_")
    lines.append("")
    return "\n".join(lines)
