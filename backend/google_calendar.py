from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from datetime import datetime, timedelta

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/drive.file"
]

# ----------------------------------------
# AUTH
# ----------------------------------------

def authenticate_google():

    flow = InstalledAppFlow.from_client_secrets_file(
        "credentials.json",
        SCOPES
    )

    creds = flow.run_local_server(port=0)

    service = build(
        "calendar",
        "v3",
        credentials=creds
    )
    drive_service = build(
    "drive",
    "v3",
    credentials=creds
    )

    return service, drive_service


# ----------------------------------------
# CREATE EVENT
# ----------------------------------------

def create_calendar_event(
    calendar_service,
    datetime_str: str,
    topics: list[str],
    drive_link: str,
    quiz: list[str]
):

    start_time = datetime.fromisoformat(datetime_str)
    end_time = start_time + timedelta(hours=1)

    event = {
        "summary": f"📚 Study: {', '.join(topics)}",

        "description": (
            f"Quiz:\n{chr(10).join(quiz)}\n\n"
            f"📄 Drive notes: {drive_link}"
        ),

        "start": {
            "dateTime": start_time.isoformat(),
            "timeZone": "Europe/Madrid",
        },

        "end": {
            "dateTime": end_time.isoformat(),
            "timeZone": "Europe/Madrid",
        },
    }

    return calendar_service.events().insert(
        calendarId="primary",
        body=event
    ).execute()

def upload_to_drive(service, filepath):

    file_metadata = {
        "name": filepath.split("/")[-1]
    }

    media = MediaFileUpload(
        filepath,
        resumable=True
    )

    uploaded = service.files().create(
        body=file_metadata,
        media_body=media,
        fields="id, webViewLink"
    ).execute()

    return uploaded["webViewLink"]

def create_quiz_file(topic: list[str], quiz: list[str], day: int):

    filename = f"study_day_{day}.txt"

    content = f"TOPICS:\n{chr(10).join(topic)}\n\nQUESTIONS:\n{chr(10).join(quiz)}"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)

    return filename