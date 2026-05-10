"""OpenAI 兼容 API 封装"""

import json
from openai import OpenAI


class LLMClient:
    """OpenAI 兼容的 LLM 客户端"""

    def __init__(self, base_url: str, api_key: str, model: str = "gpt-4o",
                 temperature: float = 0.8, max_tokens: int = 4000):
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def chat(self, system_prompt: str, user_prompt: str, temperature: float | None = None) -> str:
        """单轮对话"""
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature or self.temperature,
            max_tokens=self.max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content or ""

    def chat_json(self, system_prompt: str, user_prompt: str, temperature: float | None = None) -> dict:
        """单轮对话，返回 JSON"""
        response = self.chat(system_prompt, user_prompt, temperature)
        # 尝试提取 JSON
        text = response.strip()
        if text.startswith("```"):
            # 移除代码块标记
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # 尝试找到 JSON 部分
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
            raise ValueError(f"无法解析 JSON 响应: {text[:200]}")

    def chat_messages(self, system_prompt: str, messages: list[dict],
                      temperature: float | None = None) -> str:
        """多轮对话"""
        full_messages = [{"role": "system", "content": system_prompt}] + messages
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature or self.temperature,
            max_tokens=self.max_tokens,
            messages=full_messages,
        )
        return response.choices[0].message.content or ""
