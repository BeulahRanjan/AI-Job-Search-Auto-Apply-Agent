
import ollama
import json

from services.resume_parser import ResumeParser
from services.resume_analyzer import ResumeAnalyzer

# Step 1: Extract resume text
parser = ResumeParser("data/resume.pdf")

resume = parser.parse()

# Step 2: Analyze resume using Ollama
analyzer = ResumeAnalyzer()

profile = analyzer.analyze(resume["text"])

# Step 3: Display structured information
print("\n========== AI RESUME ANALYSIS ==========\n")

print(json.dumps(profile, indent=4))

# Step 4: Save profile
with open(
    "data/resume_profile.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        profile,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\nResume profile saved successfully!")