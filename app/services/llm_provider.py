from __future__ import annotations
from abc import ABC, abstractmethod
import os, json
from typing import Any, Dict
from app.utils.logger import get_logger
import httpx

logger = get_logger("LLMProvider")

class LLMProvider(ABC):
    @abstractmethod
    async def complete(self, prompt: str, stream: bool = False) -> str:
        ...

class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model

    async def complete(self, prompt: str, stream: bool = False) -> str:
        if not self.api_key:
            return "[OpenAI API key missing] " + prompt[:200]
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {"model": self.model, "messages": [{"role":"user","content": prompt}], "stream": False}
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            return data["choices"][0]["message"]["content"]

class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str | None = None, model: str = "claude-3-5-sonnet-20240620"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model

    async def complete(self, prompt: str, stream: bool = False) -> str:
        if not self.api_key:
            return "[Anthropic API key missing] " + prompt[:200]
        url = "https://api.anthropic.com/v1/messages"
        headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        payload = {"model": self.model, "max_tokens": 512, "messages": [{"role":"user","content": prompt}]}
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            return "".join(block.get("text","") for block in data["content"] if block.get("type")=="text")

class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str | None = None, model: str = "gemini-1.5-flash"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.model = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")
        
    async def complete(self, prompt: str, stream: bool = False) -> str:
        if not self.api_key:
            return "[Google API key missing] " + prompt[:200]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"
        #" :generateContent"
        #url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        print("prompt is: ", prompt)
        payload = {"contents":[{"parts":[{"text": prompt}]}]}
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            data = r.json()
            print("response from gemini api: ", data)
            return data["candidates"][0]["content"]["parts"][0]["text"]

def get_provider(name: str) -> LLMProvider:
    name = (name or "openai").lower()
    if name == "anthropic":
        return AnthropicProvider()
    if name == "gemini":
        return GeminiProvider()
    return OpenAIProvider()
