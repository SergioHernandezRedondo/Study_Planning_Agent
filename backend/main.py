from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pathlib import Path
import shutil
import os
import traceback

from llm import (
    extract_topics,
    generate_study_plan,
    parse_constraints,
    schedule_study_plan
)

from parser import extract_text_from_file
from google_calendar import (
    authenticate_google,
    create_calendar_event,
    create_quiz_file,
    
    upload_to_drive
)
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# MAIN PIPELINE
# -----------------------------

@app.post("/process")
async def process_files(
    files: list[UploadFile] = File(...),
    constraints: str = Form(default="")
):

    processed_files = []
    rejected_files = []
    all_topics = []

    # -------------------------
    # 1. FILE INGESTION
    # -------------------------

    for file in files:

        ext = Path(file.filename).suffix.lower()

        if ext not in [".pdf", ".md", ".txt"]:
            rejected_files.append(file.filename)
            continue

        save_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            text = extract_text_from_file(save_path)

            topics = extract_topics(text)

            for t in topics["topics"]:
                all_topics.append({
                    "name": t["name"],
                    "subtopics": t.get("subtopics", []),
                    "summary": t.get("summary", ""),
                    "source": file.filename
                })

            processed_files.append(file.filename)

        except Exception:
            print("\n🔥 ERROR:")
            traceback.print_exc()
            rejected_files.append(file.filename)

    # -------------------------
    # 2. STUDY PLAN
    # -------------------------

    study_plan = generate_study_plan(all_topics)

    # -------------------------
    # 3. CONSTRAINTS (NATURAL LANGUAGE)
    # -------------------------

    parsed_constraints = {}
    
    if constraints:
        parsed_constraints = parse_constraints(constraints)
    print("Parsed constraints:", parsed_constraints)

    # -------------------------
    # 4. SCHEDULING
    # -------------------------

    calendar = schedule_study_plan(
        study_plan=study_plan,
        constraints=parsed_constraints
    )
    for i, day in enumerate(calendar["calendar"]):
        day["quiz"] = study_plan["study_plan"][i]["quiz"]
    print("Generated calendar:", calendar)

    # -------------------------
    # 5. RESPONSE
    # -------------------------

    return {
        "processed_files": processed_files,
        "rejected_files": rejected_files,
        "topics": all_topics,
        "study_plan": study_plan,
        "calendar": calendar,
        "constraints": parsed_constraints
    }

class CalendarRequest(BaseModel):
    calendar: list

@app.post("/sync-calendar")
async def sync_calendar(data: CalendarRequest):

    calendar_service, drive_service = authenticate_google()

    results = []

    for item in data.calendar:

        # 1. Crear archivo local con quiz
        filepath = create_quiz_file(
            topic=item["topics"],
            quiz=item.get("quiz", []),
            day=item.get("day", 0)
        )

        # 2. Subir a Drive
        drive_link = upload_to_drive(drive_service, filepath)

        # 3. Crear evento en Calendar
        event = create_calendar_event(
            calendar_service,
            datetime_str=item["datetime"],
            topics=item["topics"],
            drive_link=drive_link,
            quiz=item.get("quiz", [])
        )

        results.append({
            "event_id": event["id"],
            "drive_link": drive_link
        })

    return {
        "status": "success",
        "results": results
    }