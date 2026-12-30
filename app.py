"""
AI Technical Interview Simulator - Web Application (Day 8 Streamlit UI)
- Streamlit UI with Dark & Light Mode High-Contrast Cards
- Sentence Transformers (all-MiniLM-L6-v2) for Local Hybrid Semantic Scoring
- Gemini 3.5 Flash Lite for Adaptive Probing & Lightweight Scolding
- Relational SQLite Persistence
"""
import streamlit as st
import sys
import os

# Ensure src path is accessible
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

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

# Page Configuration
st.set_page_config(
    page_title="AI Technical Interview Simulator",
    page_icon="🎙️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Initialize Database
init_db()

# High-Contrast Custom CSS (Optimized for Dark & Light Themes)
st.markdown("""
<style>
    .main-header { 
        font-size: 2.3rem; 
        font-weight: 800; 
        color: #38BDF8 !important; 
        margin-bottom: 0.2rem; 
    }
    .sub-header { 
        font-size: 1.05rem; 
        color: #94A3B8 !important; 
        margin-bottom: 1.8rem; 
    }
    .stButton>button { 
        width: 100%; 
        border-radius: 8px; 
        font-weight: 700; 
        padding: 0.5rem 1rem;
    }
    
    /* High-Contrast Question Card */
    .question-card { 
        background-color: #1E293B !important; 
        color: #F8FAFC !important; 
        padding: 1.4rem; 
        border-radius: 10px; 
        margin-bottom: 1.2rem; 
        border-left: 6px solid #38BDF8; 
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    .question-card strong {
        color: #38BDF8 !important;
        font-size: 1.1rem;
        display: block;
        margin-bottom: 0.5rem;
    }
    .question-card p {
        color: #F1F5F9 !important;
        font-size: 1.15rem;
        line-height: 1.5;
        margin: 0;
    }

    /* High-Contrast Follow-up Probing Card */
    .probing-card { 
        background-color: #312E81 !important; 
        color: #EEF2FF !important; 
        padding: 1.4rem; 
        border-radius: 10px; 
        margin-bottom: 1.2rem; 
        border-left: 6px solid #A855F7; 
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    .probing-card strong {
        color: #C084FC !important;
        font-size: 1.1rem;
        display: block;
        margin-bottom: 0.5rem;
    }
    .probing-card p {
        color: #FAF5FF !important;
        font-size: 1.1rem;
        line-height: 1.5;
        font-style: italic;
        margin: 0;
    }

    /* Score Details Badge */
    .score-badge {
        background-color: #064E3B;
        color: #6EE7B7 !important;
        padding: 0.8rem 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border: 1px solid #059669;
    }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if "session_active" not in st.session_state:
    st.session_state.session_active = False
if "current_question_idx" not in st.session_state:
    st.session_state.current_question_idx = 0
if "questions" not in st.session_state:
    st.session_state.questions = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "username" not in st.session_state:
    st.session_state.username = ""
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "awaiting_follow_up" not in st.session_state:
    st.session_state.awaiting_follow_up = False
if "follow_up_prompt" not in st.session_state:
    st.session_state.follow_up_prompt = ""
if "main_answer_submitted" not in st.session_state:
    st.session_state.main_answer_submitted = False

# Sidebar Setup Zone
with st.sidebar:
    st.markdown("### ⚙️ Interview Setup")
    if not st.session_state.session_active:
        username_input = st.text_input("👤 Candidate Username", value=st.session_state.username, placeholder="e.g. Ishaan").strip()
        
        domain = st.selectbox(
            "📚 Technical Domain", 
            ["Python", "Java", "DSA", "DBMS", "Computer Networks", "ML"]
        )
        
        difficulty = st.selectbox(
            "⚡ Difficulty Level", 
            ["beginner", "intermediate", "advanced"]
        )
        
        num_q = 3
        
        if st.button("🚀 Start Interview Round", type="primary"):
            if not username_input:
                st.error("Username cannot be empty!")
            else:
                st.session_state.username = username_input
                st.session_state.user_id = get_or_create_user(username_input)
                
                # Fetch questions
                all_q = load_questions("data/questions.json")
                selected_q = get_session_questions(all_q, domain, difficulty, count=num_q)
                
                if not selected_q:
                    st.error("No questions found for this combination!")
                else:
                    st.session_state.questions = selected_q
                    st.session_state.session_id = create_session(st.session_state.user_id, domain, difficulty)
                    st.session_state.session_active = True
                    st.session_state.current_question_idx = 0
                    st.session_state.awaiting_follow_up = False
                    st.session_state.main_answer_submitted = False
                    st.rerun()
    else:
        st.success(f"👤 Candidate: **{st.session_state.username}**")
        st.info(f"🆔 Session ID: **{st.session_state.session_id}**")
        if st.button("❌ Quit & Reset Session", type="secondary"):
            st.session_state.session_active = False
            st.session_state.current_question_idx = 0
            st.session_state.questions = []
            st.session_state.awaiting_follow_up = False
            st.session_state.main_answer_submitted = False
            st.rerun()

# Main Header
st.markdown('<div class="main-header">🎙️ AI Technical Interview Simulator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Real-time Hybrid Semantic Scoring + Senior Adaptive Probing Engine</div>', unsafe_allow_html=True)

# Active Interview Flow
if st.session_state.session_active:
    idx = st.session_state.current_question_idx
    total_q = len(st.session_state.questions)
    
    if idx < total_q:
        q = st.session_state.questions[idx]
        
        st.markdown(f"#### 📝 Question {idx + 1} of {total_q}")
        
        # High-contrast Question Card
        st.markdown(f"""
        <div class="question-card">
            <strong>TECHNICAL QUESTION:</strong>
            <p>{q['question']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Step 1: Capture Main Answer
        if not st.session_state.main_answer_submitted:
            user_ans = st.text_area("Your Explanation / Answer:", key=f"ans_input_{idx}", height=130, placeholder="Explain core mechanisms, time/space complexity, or definitions...")
            
            if st.button("Submit Answer ➔", type="primary", key=f"sub_btn_{idx}"):
                if not user_ans.strip():
                    st.warning("Please enter your answer before submitting!")
                else:
                    with st.spinner("⏳ Running Local Dense Semantic Evaluation..."):
                        score, feedback, _ = evaluate_answer(
                            candidate_answer=user_ans,
                            model_answer=q["ideal_answer"],
                            keywords=q.get("keywords", [])
                        )
                    
                    save_answer(
                        session_id=st.session_state.session_id,
                        question_id=q["id"],
                        question_text=q["question"],
                        user_answer=user_ans,
                        feedback=feedback,
                        score=score
                    )
                    
                    with st.spinner("⏳ AI Senior Interviewer is reviewing and preparing cross-examination..."):
                        follow_up = generate_adaptive_follow_up(
                            question=q["question"],
                            model_answer=q["ideal_answer"],
                            candidate_answer=user_ans
                        )
                    
                    st.session_state.follow_up_prompt = follow_up
                    st.session_state.awaiting_follow_up = True
                    st.session_state.main_answer_submitted = True
                    st.rerun()
                    
        # Step 2: Show Score Details & Adaptive Follow-up Probing
        else:
            history = get_session_history(st.session_state.session_id)
            current_q_data = [h for h in history if h["question_id"] == q["id"] and "FOLLOW-UP:" not in h["question_text"]]
            
            if current_q_data:
                score_val = current_q_data[-1]["score"]
                feedback_val = current_q_data[-1]["feedback"]
                st.markdown(f"""
                <div class="score-badge">
                    <strong>✓ Answer Evaluated: Hybrid Score {score_val}/10.0</strong><br>
                    <span style="font-size: 0.95rem;">{feedback_val}</span>
                </div>
                """, unsafe_allow_html=True)
            
            # High-contrast Probing Card
            st.markdown(f"""
            <div class="probing-card">
                <strong>🎙️ SENIOR INTERVIEWER FOLLOW-UP:</strong>
                <p>"{st.session_state.follow_up_prompt}"</p>
            </div>
            """, unsafe_allow_html=True)
            
            fu_ans = st.text_area("Your Response to Interviewer:", key=f"fu_input_{idx}", height=110, placeholder="Address the interviewer's critique or explain the probed edge case...")
            
            if st.button("Submit Follow-up Response ➔", type="primary", key=f"fu_btn_{idx}"):
                if not fu_ans.strip():
                    st.warning("Please type your response to the follow-up question!")
                else:
                    with st.spinner("Evaluating your response..."):
                        fu_score, fu_feedback, _ = evaluate_answer(
                            candidate_answer=fu_ans,
                            model_answer=q["ideal_answer"],
                            keywords=q.get("keywords", [])
                        )
                    
                    save_answer(
                        session_id=st.session_state.session_id,
                        question_id=q["id"],
                        question_text=f"FOLLOW-UP: {st.session_state.follow_up_prompt}",
                        user_answer=fu_ans,
                        feedback=fu_feedback,
                        score=fu_score
                    )
                    
                    # Next Question Transition
                    st.session_state.current_question_idx += 1
                    st.session_state.main_answer_submitted = False
                    st.session_state.awaiting_follow_up = False
                    st.session_state.follow_up_prompt = ""
                    st.rerun()

    else:
        # Complete Session Screen
        complete_session(st.session_state.session_id)
        st.balloons()
        st.markdown("## 📊 Technical Interview Round Completed!")
        
        history = get_session_history(st.session_state.session_id)
        main_history = [h for h in history if "FOLLOW-UP:" not in h["question_text"]]
        total_score = sum(h["score"] for h in main_history)
        avg_score = round(total_score / len(main_history), 1) if main_history else 0.0
        
        if avg_score >= 7.0:
            st.success(f"🌟 **Strong Hire / Clear Pass!** Overall Average Score: **{avg_score}/10.0**")
        elif avg_score >= 4.0:
            st.warning(f"⚠️ **Borderline Attempt!** Overall Average Score: **{avg_score}/10.0**. Work on depth and exact mechanics.")
        else:
            st.error(f"🚨 **Disqualified / Needs Fundamental Work!** Overall Average Score: **{avg_score}/10.0**.")
            
        st.markdown("### 📋 Complete Round Audit")
        for h in history:
            if "FOLLOW-UP:" in h["question_text"]:
                st.markdown(f"""
                > 🎙️ **{h['question_text']}**  
                > **Your Reply:** `{h['user_answer']}`  
                > **Score:** `{h['score']}/10.0` | `{h['feedback']}`
                """)
            else:
                st.markdown(f"""
                ---
                ##### **Q: {h['question_text']}**
                * **Your Main Answer:** `{h['user_answer']}`
                * **Main Score:** `{h['score']}/10.0` | `{h['feedback']}`
                """)
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Start New Interview Session", type="primary"):
            st.session_state.session_active = False
            st.session_state.current_question_idx = 0
            st.session_state.questions = []
            st.session_state.awaiting_follow_up = False
            st.session_state.main_answer_submitted = False
            st.rerun()

else:
    st.info("👈 Please enter your **Username**, choose a **Domain** & **Difficulty** in the sidebar, and click **Start Interview Round**!")



