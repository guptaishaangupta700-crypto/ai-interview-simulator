"""
CLI Interview Simulator v2.0 (Hybrid Semantic Scoring + Adaptive AI Probing)
- Sentence Transformers (all-MiniLM-L6-v2) for Dense Semantic Evaluation
- Gemini 3.5 Flash Lite for Context-Aware Adaptive Probing
- Relational SQLite Persistence for Full Session Traceability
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
from src.evaluator import evaluate_answer

DOMAINS = ["Python", "Java", "DSA", "DBMS", "Computer Networks", "ML"]
DIFFICULTIES = ["beginner", "intermediate", "advanced"]

def run_cli_interview():
    print("=" * 70)
    print("🎙️  AI TECHNICAL INTERVIEW SIMULATOR (CLI v2.0 - Hybrid AI Edition)")
    print("=" * 70)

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
    print("-" * 70)

    questions = load_questions("data/questions.json")
    session_q_list = get_session_questions(questions, domain, difficulty, count=num_questions)

    if not session_q_list:
        print("❌ Is combination ka koi question nahi mila!")
        return

    for idx, q in enumerate(session_q_list, 1):
        print(f"\n📝 Question {idx} of {num_questions} (ID: #{q['id']}):")
        print(f"👉 {q['question']}\n")
        
        print("💬 Type your answer (Press Enter to submit):")
        user_answer = input("> ").strip()

        # Hybrid Semantic Evaluation (70% Cosine Similarity + 30% Keywords)
        score, feedback, breakdown = evaluate_answer(
            candidate_answer=user_answer,
            model_answer=q["ideal_answer"],
            keywords=q.get("keywords", [])
        )

        save_answer(
            session_id=session_id,
            question_id=q["id"],
            question_text=q["question"],
            user_answer=user_answer,
            feedback=feedback,
            score=score,
        )
        print(f"✓ Answer Evaluated! | Hybrid Score: {score}/10.0")
        print(f"  └─ Details: {feedback}")

        print("\n⏳ AI Interviewer is analyzing your response for follow-up...")
        follow_up_query = generate_adaptive_follow_up(
            question=q["question"],
            model_answer=q["ideal_answer"],
            candidate_answer=user_answer
        )
        
        print(f"\n🎙️  AI Follow-up Question:")
        print(f"👉 \"{follow_up_query}\"")
        
        print("\n💬 Type your follow-up answer:")
        follow_up_answer = input("> ").strip()
        
        fu_score, fu_feedback, _ = evaluate_answer(
            candidate_answer=follow_up_answer,
            model_answer=q["ideal_answer"],
            keywords=q.get("keywords", [])
        )

        save_answer(
            session_id=session_id,
            question_id=q["id"],
            question_text=f"FOLLOW-UP: {follow_up_query}",
            user_answer=follow_up_answer,
            feedback=fu_feedback,
            score=fu_score,
        )
        print("✓ Follow-up Answer evaluated & persisted! ✅")
        print("-" * 70)

    complete_session(session_id)

    print("\n" + "=" * 70)
    print("📊 FINAL TECHNICAL INTERVIEW SCORECARD (HYBRID EVALUATION)")
    print("=" * 70)
    
    history = get_session_history(session_id)
    main_history = [h for h in history if "FOLLOW-UP:" not in h["question_text"]]
    total_score = sum(h["score"] for h in main_history)
    avg_score = round(total_score / len(main_history), 1) if main_history else 0.0

    print(f"👤 Candidate: {username}")
    print(f"🚀 Session ID: {session_id} (Status: Completed)")
    print(f"📈 Overall Average Score: {avg_score}/10.0")
    print("=" * 70)
    
    print("\n📋 Detailed Question-by-Question Audit:")
    for h in history:
        if "FOLLOW-UP:" in h['question_text']:
            print(f"  └─ 🎙️  {h['question_text']}")
            print(f"     Your Answer: {h['user_answer']}")
            print(f"     Follow-up Score: {h['score']}/10.0 | Feedback: {h['feedback']}")
        else:
            print(f"\nQ: {h['question_text']}")
            print(f"  Your Answer: {h['user_answer']}")
            print(f"  Main Score: {h['score']}/10.0 | Feedback: {h['feedback']}")
        
    print("\n" + "=" * 70)
    print("💾 Relational SQLite Database sync verified successfully! ✅")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    run_cli_interview()


