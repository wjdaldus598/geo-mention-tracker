"""각 AI 제공자에게 동일한 질문을 던지고 텍스트 응답을 반환한다.
API 키가 없는 provider는 자동으로 건너뛴다 (tracker.py에서 처리)."""

import os
import requests


def query_openai(question: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    resp = client.chat.completions.create(
        model="gpt-4o-search-preview",
        messages=[{"role": "user", "content": question}],
    )
    return resp.choices[0].message.content


def query_anthropic(question: str) -> str:
    from anthropic import Anthropic
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    resp = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": question}],
    )
    return "".join(block.text for block in resp.content if block.type == "text")


def query_gemini(question: str) -> str:
    import google.generativeai as genai
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
    model = genai.GenerativeModel("gemini-2.0-flash")
    resp = model.generate_content(question)
    return resp.text


def query_perplexity(question: str) -> str:
    resp = requests.post(
        "https://api.perplexity.ai/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}"},
        json={
            "model": "sonar",
            "messages": [{"role": "user", "content": question}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


PROVIDERS = {
    "openai": query_openai,
    "anthropic": query_anthropic,
    "gemini": query_gemini,
    "perplexity": query_perplexity,
}

REQUIRED_ENV = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "perplexity": "PERPLEXITY_API_KEY",
}
