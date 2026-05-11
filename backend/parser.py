from pypdf import PdfReader
from pathlib import Path


SUPPORTED_EXTENSIONS = [".pdf", ".md", ".txt"]


def extract_text_from_file(file_path: str) -> str:
    path = Path(file_path)

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}")

    if extension == ".txt":
        return path.read_text(encoding="utf-8")

    if extension == ".md":
        return path.read_text(encoding="utf-8")

    if extension == ".pdf":
        reader = PdfReader(file_path)

        text = ""

        for page in reader.pages:
            extracted = page.extract_text()

            if extracted:
                text += extracted + "\n"

        return text

    return ""