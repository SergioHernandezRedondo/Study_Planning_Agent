import json
import re
import os
from dotenv import load_dotenv
from groq import Groq
from datetime import datetime

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -----------------------------
# PROMPTS
# -----------------------------

PROMPT_TEMPLATE = """
You are a study material analyzer.

Extract:
- main topics
- subtopics
- short summary

Return ONLY valid JSON.

Format:
{{
  "topics": [
    {{
      "name": "...",
      "subtopics": ["..."],
      "summary": "..."
    }}
  ]
}}

TEXT:
{content}
"""

STUDY_PLANNER_PROMPT = """
You are a study planner AI.

You will receive a list of topics extracted from documents.

Your job:
- Organize them into a study plan of N days
- Group related topics together
- Create short review questions per day
- Ensure progression from simple → advanced

Return ONLY valid JSON.

Format:
{{
  "study_plan": [
    {{
      "day": 1,
      "topics": [],
      "tasks": [],
      "quiz": []
    }}
  ]
}}

TOPICS:
{topics}
"""

CONSTRAINT_PARSER_PROMPT = """
Extract scheduling constraints from user input.

Return ONLY valid JSON.

Data:
- Today's date is {today}.

Fields:
- start_date: ISO date. If nothing is specified, enter the first weekday (mon, tue, wed, thu, fri, sat, sun) and day on ISO format which it can start (Ej: 2023-10-01 mon).
- start_time: HH:MM If nothing is specified, default to "18:00"
- allowed_weekdays: ["mon","tue","wed","thu","fri","sat","sun"]
- max_sessions_per_day: number (optional)

User input:
{text}
"""

SCHEDULE_PROMPT = """
You convert a study plan into a calendar schedule.

Rules:
- Convert day-based plan into real datetimes
- Respect start_date and start_time
- Only use allowed weekdays
- Skip disallowed days
- Keep study order strictly

Return ONLY valid JSON:

{{
  "calendar": [
    {{
      "datetime": "ISO-8601",
      "topics": []
    }}
  ]
}}

User constraints:
{constraints}

Study plan:
{study_plan}
"""

QUIZ_PROMPT = """
Generate difficult study questions from this material.

Rules:
- Focus on conceptual understanding
- Avoid trivial memorization
- Generate 3 questions
- Multiple choice
- 4 options
- One correct answer

Return ONLY JSON.

Format:
{
  "questions": [
    {
      "question": "...",
      "options": ["...", "...", "...", "..."],
      "answer": 0
    }
  ]
}

TEXT:
{content}
"""

# -----------------------------
# CORE FUNCTIONS
# -----------------------------

def extract_topics(text: str):
    prompt = PROMPT_TEMPLATE.format(content=text[:12000])

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    content = clean_json(response.choices[0].message.content)

    return safe_json(content)


def generate_study_plan(topics: list):
    prompt = STUDY_PLANNER_PROMPT.format(
        topics=json.dumps(topics, ensure_ascii=False)
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    content = clean_json(response.choices[0].message.content)

    return safe_json(content)


def parse_constraints(text: str):
    now = datetime.now()
    context = {
    "today": now.date().isoformat(),  # ISO 8601 estable
    "weekday": now.strftime("%a").lower(),  # mon/tue/wed...
    }
    print(context)
    prompt = CONSTRAINT_PARSER_PROMPT.format(today=str(context), text=text)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    content = clean_json(response.choices[0].message.content)

    return safe_json(content)


def schedule_study_plan(study_plan: dict, constraints: dict):
    try:
        dt = datetime.fromisoformat(constraints["start_date"])
        day = dt.strftime("%a").lower()
        constraints["start_weekday"] = day
    except Exception:
        pass
    prompt = SCHEDULE_PROMPT.format(
        study_plan=json.dumps(study_plan, ensure_ascii=False),
        constraints=json.dumps(constraints, ensure_ascii=False)
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    content = clean_json(response.choices[0].message.content)

    return safe_json(content)

# -----------------------------
# JSON UTIL
# -----------------------------

def clean_json(text: str) -> str:
    text = text.replace("```json", "").replace("```", "")
    match = re.search(r"\{.*\}", text, re.DOTALL)

    if match:
        return match.group(0)

    raise ValueError(f"No valid JSON found:\n{text}")


def safe_json(text: str):
    try:
        return json.loads(text)
    except Exception as e:
        raise ValueError(f"JSON parse error: {e}\nRAW:\n{text}")