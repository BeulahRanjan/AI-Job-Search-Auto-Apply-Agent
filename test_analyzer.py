
import json
from pathlib import Path

from services.resume_parser import ResumeParser
from services.resume_profile_builder import ResumeProfileBuilder


RESUME_PATH = Path("data/resume.pdf")
PROFILE_PATH = Path("data/resume_profile.json")


def main():
    print("Extracting resume text...")
    parser = ResumeParser(RESUME_PATH)
    resume = parser.parse()

    print("Extracted characters:", resume["character_count"])

    print("\nBuilding structured resume profile...")

    builder = ResumeProfileBuilder()
    profile = builder.build(resume["text"])

    # Save only after validation succeeds.
    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(PROFILE_PATH, "w", encoding="utf-8") as file:
        json.dump(
            profile,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== RESUME PROFILE ==========\n")
    print(json.dumps(profile, indent=4, ensure_ascii=False))

    print("\nResume profile saved successfully!")


if __name__ == "__main__":
    main()
