import json
import random


def load_questions(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_random_question(questions, domain, difficulty):
    matches = []
    for q in questions:
        if q["domain"] == domain and q["difficulty"] == difficulty:
            matches.append(q)

    if not matches:
        return None
    return random.choice(matches)
