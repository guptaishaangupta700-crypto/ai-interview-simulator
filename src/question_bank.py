"""
Question bank loader and retrieval utilities.
"""

import json
import random


def load_questions(filepath: str = "data/questions.json") -> list[dict]:
    """Loads questions from JSON storage."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: {filepath} not found!")
        return []
    except json.JSONDecodeError:
        print(f"❌ Error: {filepath} contains invalid JSON!")
        return []


def get_random_question(questions: list[dict], domain: str, difficulty: str) -> dict | None:
    """Returns a single random question matching domain and difficulty."""
    filtered = [
        q for q in questions
        if q.get("domain", "").lower() == domain.lower()
        and q.get("difficulty", "").lower() == difficulty.lower()
    ]
    if not filtered:
        return None
    return random.choice(filtered)


def get_session_questions(questions: list[dict], domain: str, difficulty: str, count: int = 3) -> list[dict]:
    """
    Returns 'count' unique questions for a session.
    Falls back to broader domain questions if exact difficulty count is insufficient.
    """
    primary_pool = [
        q for q in questions
        if q.get("domain", "").lower() == domain.lower()
        and q.get("difficulty", "").lower() == difficulty.lower()
    ]

    if len(primary_pool) >= count:
        return random.sample(primary_pool, count)

    domain_pool = [q for q in questions if q.get("domain", "").lower() == domain.lower()]
    if len(domain_pool) >= count:
        return random.sample(domain_pool, count)

    random.shuffle(domain_pool)
    return domain_pool

