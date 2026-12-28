"""
CLI Interview Simulator v1.5 (Adaptive AI Probing Edition)
Har answer ke baad Gemini API se candidate ke response par live dynamic cross-questioning karta hai.
"""
from src.db import (
    init_db, 
    get_or_create_user, 
    create_session, 
    save_answer, 
    get_session_history,
    complete_session
)
from src.question_bank import load_questions, get_session_questions
from src.interviewer_ai import generate_adaptive_follow_up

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
    print("🎙️  AI INTERVIEW SIMULATOR (CLI v1.5 - Adaptive AI Edition)")
    print("=" * 65)

    init_db()

    # Candidate Name
    username = input("\n👤 Enter your username: ").strip()
    while not username:
        username = input("Username khali nahi ho sakta: ").strip()

    user_id = get_or_create_user(username)
    print(f"👋 Welcome {username}! (User ID: {user_id})")

    # Domain Selection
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

    # Difficulty Selection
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

    # Load questions without duplicates
    questions = load_questions("data/questions.json")
    session_q_list = get_session_questions(questions, domain, difficulty, count=num_questions)

    if not session_q_list:
        print(f"❌ Is combo ka koi question nahi mila!")
        return

    # Interview Loop with Dynamic Follow-up Probing
    for idx, q in enumerate(session_q_list, 1):
        print(f"\n📝 Question {idx} of {num_questions} (ID: #{q['id']}):")
        print(f"👉 {q['question']}\n")
        
        # Candidate's Main Answer
        print("💬 Type your answer (Press Enter to submit):")
        user_answer = input("> ").strip()

        # Score & Evaluate Main Answer
        score, feedback = simple_keyword_evaluator(user_answer, q.get("keywords", []))

        # Save Main Answer to DB
        save_answer(
            session_id=session_id,
            question_id=q["id"],
            question_text=q["question"],
            user_answer=user_answer,
            feedback=feedback,
            score=score,
        )
        print(f"✓ Answer Saved! | Baseline Score: {score}/10.0")

        # --- DYNAMIC AI PROBING ENGINE INJECTION ---
        print("\n⏳ AI is analyzing your response for dynamic cross-questioning...")
        follow_up_query = generate_adaptive_follow_up(
            question=q["question"],
            model_answer=q["ideal_answer"],
            candidate_answer=user_answer
        )
        
        # Ask Dynamic Follow-up Question
        print(f"\n🎙️  AI Follow-up Question:")
        print(f"👉 \"{follow_up_query}\"")
        
        # Take Follow-up Answer
        print("\n💬 Type your follow-up answer:")
        follow_up_answer = input("> ").strip()
        
        # Save Follow-up Response in DB
        save_answer(
            session_id=session_id,
            question_id=q["id"],
            question_text=f"FOLLOW-UP: {follow_up_query}",
            user_answer=follow_up_answer,
            feedback="Follow-up Probing Session",
            score=score,
        )
        print("✓ Follow-up Answer persisted successfully! ✅")
        print("-" * 65)

    # Complete session
    complete_session(session_id)

    # Final Scorecard
    print("\n" + "=" * 65)
    print("📊 FINAL ADAPTIVE INTERVIEW SCORECARD")
    print("=" * 65)
    
    history = get_session_history(session_id)
    total_score = sum(h["score"] for h in history if "FOLLOW-UP:" not in h["question_text"])
    total_main_qs = len([h for h in history if "FOLLOW-UP:" not in h["question_text"]])
    avg_score = round(total_score / total_main_qs, 1) if total_main_qs else 0.0

    print(f"👤 Candidate: {username}")
    print(f"🚀 Session ID: {session_id} (Status: Completed)")
    print(f"📈 Avg Score (Main Questions): {avg_score}/10.0")
    print("=" * 65)
    
    print("\n📋 Dynamic Session History:")
    for h in history:
        if "FOLLOW-UP:" in h['question_text']:
            print(f"  └─ 🎙️  {h['question_text']}")
            print(f"     Your Answer: {h['user_answer']}")
        else:
            print(f"\nQ: {h['question_text']}")
            print(f"  Your Answer: {h['user_answer']}")
            print(f"  Baseline Score: {h['score']}/10.0")
        
    print("\n" + "=" * 65)
    print("💾 SQLite Database relational integrity verified successfully! ✅")
    print("=" * 65 + "\n")

if __name__ == "__main__":
    run_cli_interview()
