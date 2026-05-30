import anthropic
from llm.base import BaseLLM


class ClaudeLLM(BaseLLM):
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def chat(self, system: str, user: str) -> str:
        msg = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return msg.content[0].text
