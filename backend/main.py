from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

from pathlib import Path
import shutil
import os
import traceback

from llm import extract_topics, generate_study_plan
from parser import extract_text_from_file

from google_calendar import (
    authenticate_google,
    create_calendar_event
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

@app.post("/process")
async def process_files(files: list[UploadFile] = File(...)):
    processed_files = []
    rejected_files = []
    all_topics = []

    for file in files:
        extension = Path(file.filename).suffix.lower()

        if extension not in [".pdf", ".md", ".txt"]:
            rejected_files.append(file.filename)
            continue

        save_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            text = extract_text_from_file(save_path)

            topics = extract_topics(text)

            # 🔥 IMPORTANTE: aplanar estructura
            for t in topics["topics"]:
                all_topics.append({
                    "name": t["name"],
                    "subtopics": t.get("subtopics", []),
                    "summary": t.get("summary", ""),
                    "source": file.filename
                })

            processed_files.append(file.filename)

        except Exception as e:
            print("\n🔥 FULL ERROR TRACE:")
            traceback.print_exc()
            rejected_files.append(f"{file.filename}: {str(e)}")

    study_plan = generate_study_plan(all_topics)

    print(study_plan)
    
    service = authenticate_google()

    for day_data in study_plan["study_plan"]:

        topic = ", ".join(day_data["topics"])

        create_calendar_event(
            service,
            topic,
            day_data["day"]
        )

    return {
        "processed_files": processed_files,
        "rejected_files": rejected_files,
        "results": study_plan
    }