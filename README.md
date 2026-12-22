# ai-chat-exporter

Convert exported AI chats into clean Markdown you can archive, search and
share — and estimate tokens and API cost **locally**. No API keys, no uploads,
your chats never leave your machine.

Built by [Santosh Patel](https://github.com/git02062002).

## Why

AI chat exports are messy JSON. If you use AI tools every day, your best
conversations are locked in a format you can't read, grep, or put in your
notes. This tool turns them into readable Markdown in one command.

## Install

```bash
pip install ai-chat-exporter
```

From source:

```bash
git clone https://github.com/git02062002/ai-chat-exporter.git
cd ai-chat-exporter
pip install .
```

## Usage

```bash
# Print Markdown to the terminal
ai-chat-exporter examples/sample-chat.json

# Save to a file, with a title
ai-chat-exporter my-chat.json -o my-chat.md --title "Project planning"

# Also estimate cost (price per 1,000 tokens, in your currency)
ai-chat-exporter my-chat.json -o my-chat.md --price-per-1k-tokens 0.003
```

## Supported export shapes

- `[{"role": "user", "content": "..."}, ...]`
- `{"messages": [...]}` / `{"chat_messages": [...]}`
- ChatGPT-style exports with a `mapping` object
- Message content as a string, a `parts` list, or text blocks

## Token estimates

Token counts are a local approximation (~4 characters per token for English),
meant for planning and comparing chats — not billing-accurate counts.

## Development

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] HTML output with a clean reading theme
- [ ] Support more export formats (Claude, Gemini)
- [ ] Split a full account export into one file per conversation
- [ ] Search across exported chats

## Licence

MIT — see [LICENSE](LICENSE).
