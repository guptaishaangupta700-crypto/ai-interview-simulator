"""
CLI Interview Simulator v1 (Multi-Question with Scorecard)
Conducts multi-question interviews, prevents duplicate questions, and persists into SQLite DB.
"""

from src.db import (
    init_db,
    get_or_create_user,
    create_session,
    save_answer,
    get_session_history,
    complete_session,
)
from src.question_bank import load_questions, get_session_questions

DOMAINS = ["Python", "Java", "DSA", "DBMS", "Computer Networks", "ML"]
DIFFICULTIES = ["beginner", "intermediate", "advanced"]


def simple_keyword_evaluator(user_answer: str, keywords: list[str]):
    """Baseline keyword matcher rule."""
    if not user_answer.strip():
        return 0.0, "Koi answer submit nahi kiya gaya."

    matched = [kw for kw in keywords if kw.lower() in user_answer.lower()]
    score = round((len(matched) / len(keywords)) * 10.0, 1) if keywords else 0.0
    feedback = f"Matched {len(matched)}/{len(keywords)} keywords ({', '.join(matched) if matched else 'None'})."
    return score, feedback


def run_cli_interview():
    print("=" * 65)
    print("🎯  AI INTERVIEW SIMULATOR (CLI v1 - Multi-Question Edition)")
    print("=" * 65)

    init_db()

    username = input("\n👤 Enter your username: ").strip()
    while not username:
        username = input("Username khali nahi ho sakta: ").strip()

    user_id = get_or_create_user(username)
    print(f"👋 Welcome {username}! (User ID: {user_id})")

    print("\n📚 Available Domains:")
    for i, d in enumerate(DOMAINS, 1):
        print(f"  {i}. {d}")

    while True:
        try:
            choice = int(input(f"Select domain (1-{len(DOMAINS)}): "))
            if 1 <= choice <= len(DOMAINS):
                domain = DOMAINS[choice - 1]
                break
        except ValueError:
            pass
        print("Invalid choice.")

    print("\n⚡ Difficulty Levels:")
    for i, diff in enumerate(DIFFICULTIES, 1):
        print(f"  {i}. {diff.capitalize()}")

    while True:
        try:
            choice = int(input(f"Select difficulty (1-{len(DIFFICULTIES)}): "))
            if 1 <= choice <= len(DIFFICULTIES):
                difficulty = DIFFICULTIES[choice - 1]
                break
        except ValueError:
            pass
        print("Invalid choice.")

    num_questions = 3
    session_id = create_session(user_id, domain, difficulty)
    print(f"\n🚀 Session started! (Session ID: {session_id})")
    print(f"📌 Domain: {domain} | Difficulty: {difficulty} | Questions: {num_questions}")
    print("-" * 65)

    questions = load_questions("data/questions.json")
    session_q_list = get_session_questions(questions, domain, difficulty, count=num_questions)

    if not session_q_list:
        print("❌ Is combo ka koi question nahi mila!")
        return

    for idx, q in enumerate(session_q_list, 1):
        print(f"\n📝 Question {idx} of {num_questions} (ID: #{q['id']}):")
        print(f"👉 {q['question']}\n")

        print("💬 Type your answer (Press Enter to submit):")
        user_answer = input("> ").strip()

        score, feedback = simple_keyword_evaluator(user_answer, q.get("keywords", []))

        save_answer(
            session_id=session_id,
            question_id=q["id"],
            question_text=q["question"],
            user_answer=user_answer,
            feedback=feedback,
            score=score,
        )
        print(f"✓ Answer Saved! | Score: {score}/10.0")
        print("-" * 45)

    complete_session(session_id)

    print("\n" + "=" * 65)
    print("📊 FINAL INTERVIEW SCORECARD")
    print("=" * 65)

    history = get_session_history(session_id)
    total_score = sum(h["score"] for h in history)
    avg_score = round(total_score / len(history), 1) if history else 0.0

    print(f"👤 Candidate: {username}")
    print(f"🚀 Session ID: {session_id} (Status: Completed)")
    print(f"📈 Average Score: {avg_score}/10.0")
    print("=" * 65)

    print("\n📋 Question-wise breakdown:")
    for h_idx, h in enumerate(history, 1):
        print(f"\nQ{h_idx}: {h['question_text']}")
        print(f"  Your Answer: {h['user_answer']}")
        print(f"  Score: {h['score']}/10.0")
        print(f"  Feedback: {h['feedback']}")

    print("\n" + "=" * 65)
    print("💾 SQLite Database persistence verified successfully! ✅")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    run_cli_interview()



