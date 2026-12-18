
import pymupdf
from pathlib import Path


class ResumeParser:

    def __init__(self, resume_path):
        self.resume_path = Path(resume_path)

    def extract_text(self):

        if not self.resume_path.exists():
            raise FileNotFoundError(
                f"Resume not found: {self.resume_path}"
            )

        document = pymupdf.open(self.resume_path)

        extracted_text = []

        for page_number, page in enumerate(document, start=1):
            text = page.get_text()
            extracted_text.append(text)

        document.close()

        return "\n".join(extracted_text)

    def parse(self):

        resume_text = self.extract_text()

        return {
            "filename": self.resume_path.name,
            "text": resume_text,
            "character_count": len(resume_text)
        }
