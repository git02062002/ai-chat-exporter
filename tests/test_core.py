import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_chat_exporter.core import estimate_tokens, parse_messages, to_markdown


class ParseMessagesTest(unittest.TestCase):
    def test_simple_list(self):
        data = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there"},
        ]
        messages = parse_messages(data)
        self.assertEqual([m.role for m in messages], ["user", "assistant"])
        self.assertEqual(messages[1].content, "Hi there")

    def test_messages_key_and_parts(self):
        data = {"messages": [{"role": "user", "content": {"parts": ["part one", "part two"]}}]}
        messages = parse_messages(data)
        self.assertEqual(messages[0].content, "part one\npart two")

    def test_chatgpt_mapping(self):
        data = {
            "mapping": {
                "b": {"message": {"author": {"role": "assistant"}, "create_time": 2,
                                  "content": {"parts": ["answer"]}}},
                "a": {"message": {"author": {"role": "user"}, "create_time": 1,
                                  "content": {"parts": ["question"]}}},
            }
        }
        messages = parse_messages(data)
        self.assertEqual([m.content for m in messages], ["question", "answer"])

    def test_empty_messages_skipped(self):
        data = [{"role": "system", "content": ""}, {"role": "user", "content": "Hi"}]
        self.assertEqual(len(parse_messages(data)), 1)


class MarkdownTest(unittest.TestCase):
    def test_to_markdown(self):
        messages = parse_messages([{"role": "user", "content": "Hello world"}])
        output = to_markdown(messages, title="My Chat")
        self.assertIn("# My Chat", output)
        self.assertIn("## User", output)
        self.assertIn("Hello world", output)

    def test_estimate_tokens(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertGreaterEqual(estimate_tokens("hello world, this is a test"), 1)


if __name__ == "__main__":
    unittest.main()
