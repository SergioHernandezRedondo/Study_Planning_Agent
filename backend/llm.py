import ollama
import json
import re

from groq import Groq
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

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

def extract_topics(text: str):
    prompt = PROMPT_TEMPLATE.format(content=text[:12000])
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    content = response.choices[0].message.content
    content = clean_json(content)

    try:
        return json.loads(content)

    except Exception as e:
        raise ValueError(f"Error parsing JSON: {str(e)}. Raw content: {content}")

        return {
            "error": "Invalid JSON returned by model",
            "raw_response": content
        }
def generate_study_plan(topics: list[str]):
    prompt = STUDY_PLANNER_PROMPT.format(
        topics=json.dumps(topics)
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    content = response.choices[0].message.content

    return json.loads(clean_json(content))
    
def clean_json(text: str) -> str:
    text = text.replace("```json", "")
    text = text.replace("```", "")

    # intenta aislar el primer bloque JSON válido
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        return text

    return text[start:end+1]