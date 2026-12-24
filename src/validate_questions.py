import json
from pathlib import Path

# Schema Contract: allowed domains & difficulties
ALLOWED_DOMAINS = {
    "Java",
    "Python",
    "DSA",
    "DBMS",
    "Computer Networks",
    "ML",
}
ALLOWED_DIFFICULTIES = {"beginner", "intermediate", "advanced"}
REQUIRED_KEYS = {
    "id",
    "domain",
    "difficulty",
    "question",
    "ideal_answer",
    "keywords",
}


def validate_questions(file_path="data/questions.json"):
  path = Path(file_path)

  if not path.exists():
    raise FileNotFoundError(f"Questions file nahi mili: {file_path}")

  with open(path, "r", encoding="utf-8") as f:
    try:
      questions = json.load(f)
    except json.JSONDecodeError as e:
      raise ValueError(f"JSON syntax galat hai: {e}")

  if not isinstance(questions, list):
    raise ValueError("JSON ka root ek list hona chahiye!")

  seen_ids = set()

  for index, q in enumerate(questions):
    missing_keys = REQUIRED_KEYS - q.keys()
    if missing_keys:
      raise ValueError(
          f"Question index {index} (ID: {q.get('id')}) me keys missing hain:"
          f" {missing_keys}"
      )

    q_id = q["id"]

    if not isinstance(q_id, int):
      raise ValueError(f"Question ID {q_id} integer hona chahiye!")
    if q_id in seen_ids:
      raise ValueError(f"Duplicate ID mili: {q_id}")
    seen_ids.add(q_id)

    if q["domain"] not in ALLOWED_DOMAINS:
      raise ValueError(
          f"Question ID {q_id} ka domain '{q['domain']}' invalid hai. Allowed:"
          f" {ALLOWED_DOMAINS}"
      )

    if q["difficulty"] not in ALLOWED_DIFFICULTIES:
      raise ValueError(
          f"Question ID {q_id} ki difficulty '{q['difficulty']}' invalid hai."
          f" Allowed: {ALLOWED_DIFFICULTIES}"
      )

    if not isinstance(q["keywords"], list) or len(q["keywords"]) == 0:
      raise ValueError(f"Question ID {q_id} ke keywords non-empty list honi chahiye!")

    if not q["question"].strip() or not q["ideal_answer"].strip():
      raise ValueError(f"Question ID {q_id} me question ya ideal_answer khali hai!")

  print(
      f" All {len(questions)} questions validated successfully! Koi error"
      " nahi hai."
  )
  return True


if __name__ == "__main__":
  validate_questions()
