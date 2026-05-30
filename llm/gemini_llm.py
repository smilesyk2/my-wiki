import google.generativeai as genai
from llm.base import BaseLLM


class GeminiLLM(BaseLLM):
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def chat(self, system: str, user: str) -> str:
        prompt = f"{system}\n\n{user}"
        response = self.model.generate_content(prompt)
        return response.text
