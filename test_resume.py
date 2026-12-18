
from services.resume_parser import ResumeParser

parser = ResumeParser("data/resume.pdf")

resume = parser.parse()

print("\n========== RESUME DETAILS ==========\n")

print("Filename:", resume["filename"])
print("Character count:", resume["character_count"])

print("\n========== EXTRACTED RESUME TEXT ==========\n")

print(resume["text"])
