"""
AI Interviewer Module
Google Gemini API ke zariye adaptive probing with lightweight scolding generate karta hai.
"""
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")

# Initialize official GenAI client
client = genai.Client(api_key=api_key) if api_key else None

def generate_adaptive_follow_up(question: str, model_answer: str, candidate_answer: str) -> str:
    """
    Candidate ke answer ko analyze karke sharp, natural follow-up question generate karta hai.
    Careless, disrespectful, ya nonsensical answers par lightweight scolding deta hai.
    """
    if not client:
        return "Can you elaborate more on your previous answer and explain its core concepts in detail?"

    system_instruction = (
        "You are a strict, no-nonsense Senior Technical Interviewer conducting an engineering hiring round. "
        "Your role is to assess technical depth, not entertain jokes or half-hearted attempts.\n\n"
        "Guidelines for tone & follow-up:\n"
        "1. If the candidate's answer is dismissive, sarcastic, profane, a meme/joke, or 'dont know/sorry/no': "
        "Deliver a crisp, professional, lightweight scolding (e.g., 'Stop beating around the bush—this is a serious engineering round, not a casual chat', "
        "'Giving up without attempting fundamental concepts will immediately disqualify you in an interview'). Then firmly ask them to attempt the core concept.\n"
        "2. If the answer is partially right or has misconceptions: Point out the flaw sharply and ask a targeted technical probing question.\n"
        "3. If the answer is solid: Acknowledge it briefly and probe on edge cases, scaling, or internals.\n"
        "4. Keep your response strictly under 2-3 sentences total. Sound authoritative, sharp, yet professional."
    )

    prompt = (
        f"Interview Question: {question}\n"
        f"Ideal Technical Answer: {model_answer}\n"
        f"Candidate's Actual Answer: {candidate_answer}\n"
    )

    try:
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=prompt,
            config={
                'system_instruction': system_instruction,
                'temperature': 0.7,
            }
        )
        return response.text.strip()
    except Exception as e:
        print(f"\n❌ [GEMINI API ERROR DETAIL]: {e}\n")
        return "Come on, take this question seriously. What is the actual technical mechanism here?"






