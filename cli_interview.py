"""
CLI Interview Simulator v0 (Text-Based)
Terminal par interview conduct karta hai aur SQLite DB mein persist karta hai.
"""
from src.db import init_db, get_or_create_user, create_session, save_answer, get_session_history
from src.question_bank import load_questions, get_random_question

DOMAINS = ["Python", "Java", "DSA", "DBMS", "Computer Networks", "ML"]
DIFFICULTIES = ["beginner", "intermediate", "advanced"]


def simple_keyword_evaluator(user_answer: str, keywords: list[str]):
    """Baseline rule: check karta hai user ne kitne keywords mention kiye."""
    if not user_answer.strip():
        return 0.0, "Koi answer submit nahi kiya gaya."

    matched = [kw for kw in keywords if kw.lower() in user_answer.lower()]
    score = round((len(matched) / len(keywords)) * 10.0, 1)
    
    feedback = f"Matched {len(matched)}/{len(keywords)} keywords ({', '.join(matched) if matched else 'None'})."
    return score, feedback


def run_cli_interview():
    print("=" * 55)
    print("🎯  AI INTERVIEW SIMULATOR (CLI v0)")
    print("=" * 55)

    # 1. Database initialize karo
    init_db()

    # 2. Candidate username lo
    username = input("\n👤 Enter your username: ").strip()
    while not username:
        username = input("Username khali nahi ho sakta: ").strip()

    user_id = get_or_create_user(username)
    print(f"👋 Welcome {username}! (User ID: {user_id})")

    # 3. Domain select karo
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

    # 4. Difficulty select karo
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

    # 5. Session shuru karo
    session_id = create_session(user_id, domain, difficulty)
    print(f"\n🚀 Session started! (Session ID: {session_id})")
    print(f"📌 Domain: {domain} | Difficulty: {difficulty}")
    print("-" * 55)

    # 6. Question fetch karo
    questions = load_questions("data/questions.json")
    q = get_random_question(questions, domain, difficulty)

    if not q:
        print(f"❌ Is combo ka question nahi mila!")
        return

    print(f"\n📝 Question #{q['id']}:")
    print(f"👉 {q['question']}\n")

    # 7. User Answer input
    print("💬 Type your answer (Press Enter to submit):")
    user_answer = input("> ").strip()

    # 8. Evaluation & Save
    score, feedback = simple_keyword_evaluator(user_answer, q["keywords"])

    save_answer(
        session_id=session_id,
        question_id=q["id"],
        question_text=q["question"],
        user_answer=user_answer,
        feedback=feedback,
        score=score,
    )

    print("\n" + "=" * 55)
    print("📊 RESULT & EVALUATION")
    print("=" * 55)
    print(f"⭐ Score: {score}/10.0")
    print(f"💡 Feedback: {feedback}")
    print(f"📖 Model Answer: {q['ideal_answer']}")

    # 9. DB Verification
    print("\n" + "-" * 55)
    print("💾 DATABASE PERSISTENCE CHECK:")
    history = get_session_history(session_id)
    print(f"Records stored in DB for Session {session_id}: {len(history)}")
    print("=" * 55 + "\n")


if __name__ == "__main__":
    run_cli_interview()
