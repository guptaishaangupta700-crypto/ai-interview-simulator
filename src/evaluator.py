"""
Hybrid Scoring Engine
Dense Vector Embeddings (Sentence Transformers) + Lexical Keyword Matching
"""
import numpy as np
from sentence_transformers import SentenceTransformer

_model = None

def get_embedding_model():
    global _model
    if _model is None:
        print("⏳ Loading semantic model (all-MiniLM-L6-v2)... [Local Inference]")
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def calculate_cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    similarity = np.dot(vec_a, vec_b) / (norm_a * norm_b)
    return float(np.clip(similarity, 0.0, 1.0))

def evaluate_answer(candidate_answer: str, model_answer: str, keywords: list[str]) -> tuple[float, str, dict]:
    clean_ans = candidate_answer.strip()
    if not clean_ans or clean_ans.lower() in ["dont know", "no", "sorry", "pass"]:
        return 0.0, "Answer insufficient or not attempted.", {"semantic_score": 0.0, "lexical_score": 0.0}

    # 1. Lexical Score (30%)
    matched_kw = [kw for kw in keywords if kw.lower() in clean_ans.lower()] if keywords else []
    lexical_score = (len(matched_kw) / len(keywords)) * 10.0 if keywords else 5.0

    # 2. Semantic Score (70%) - Direct 2-vector unpacking
    model = get_embedding_model()
    vec_candidate, vec_model = model.encode([clean_ans, model_answer], convert_to_numpy=True)
    cos_sim = calculate_cosine_similarity(vec_candidate, vec_model)
    semantic_score = cos_sim * 10.0

    # 3. Hybrid Blending: 70% Semantic + 30% Lexical
    final_score = round((0.70 * semantic_score) + (0.30 * lexical_score), 1)
    final_score = float(np.clip(final_score, 0.0, 10.0))

    feedback = (
        f"Semantic Match: {round(semantic_score, 1)}/10.0 | "
        f"Keywords: {len(matched_kw)}/{len(keywords)} matched ({', '.join(matched_kw) if matched_kw else 'None'})"
    )
    
    breakdown = {
        "semantic_score": round(semantic_score, 1),
        "lexical_score": round(lexical_score, 1),
        "final_score": final_score,
        "matched_keywords": matched_kw
    }

    return final_score, feedback, breakdown
