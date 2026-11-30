"""질문 세트를 각 AI provider에 던지고, 브랜드/경쟁사 언급 여부를 측정해 SQLite에 기록한다.

실행: python tracker.py
매주 자동 실행하려면 .github/workflows/weekly-tracker.yml 참고.
"""

import os
import sqlite3
import time
from datetime import datetime, timezone

import yaml
from dotenv import load_dotenv

from providers import PROVIDERS, REQUIRED_ENV

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "results.db")


def load_config():
    with open(os.path.join(os.path.dirname(__file__), "config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_at TEXT NOT NULL,
            provider TEXT NOT NULL,
            question TEXT NOT NULL,
            response TEXT NOT NULL,
            brand_mentioned INTEGER NOT NULL,
            competitors_mentioned TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def find_mentions(text: str, aliases: list[str]) -> bool:
    lowered = text.lower()
    return any(alias.lower() in lowered for alias in aliases)


def run():
    config = load_config()
    conn = init_db()
    run_at = datetime.now(timezone.utc).isoformat()

    for provider_name in config["providers"]:
        env_key = REQUIRED_ENV[provider_name]
        if not os.environ.get(env_key):
            print(f"[skip] {provider_name}: {env_key} not set")
            continue

        query_fn = PROVIDERS[provider_name]

        for question in config["questions"]:
            response = None
            for attempt in range(3):
                try:
                    response = query_fn(question)
                    break
                except Exception as e:
                    print(f"[retry {attempt + 1}/3] {provider_name} / {question!r}: {e}")
                    time.sleep(15)
            if response is None:
                print(f"[error] {provider_name} / {question!r}: giving up after retries")
                continue

            brand_hit = find_mentions(response, config["brand"]["aliases"])
            competitor_hits = [
                comp["name"] for comp in config["competitors"]
                if find_mentions(response, comp["aliases"])
            ]

            conn.execute(
                "INSERT INTO results (run_at, provider, question, response, brand_mentioned, competitors_mentioned) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (run_at, provider_name, question, response, int(brand_hit), ",".join(competitor_hits)),
            )
            conn.commit()

            mark = "✅ 언급됨" if brand_hit else "❌ 언급 안됨"
            print(f"[{provider_name}] {question} -> {mark}")

            time.sleep(15)  # 무료 티어 분당 요청 제한 완화

    conn.close()


if __name__ == "__main__":
    run()
