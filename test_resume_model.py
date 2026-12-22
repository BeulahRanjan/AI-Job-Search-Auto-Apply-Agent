import json
import ollama

from services.resume_parser import ResumeParser

# Extract the latest resume
resume = ResumeParser("data/resume.pdf").extract_text()

print("Resume characters:", len(resume))
print("Analyzing resume with Ollama...")

prompt = f"""
Read this resume and extract the information below.

Return valid JSON only, using these keys:
- name
- education
- programming_languages
- frameworks_and_libraries
- databases
- developer_tools
- projects
- work_experience

Use arrays for all fields except name.
Include only information explicitly present in the resume.
Do not invent or guess anything.

RESUME:
{resume}
"""

response = ollama.chat(
    model="llama3.2:1b",
    messages=[
        {"role": "user", "content": prompt}
    ],
    format="json",
    options={
        "temperature": 0,
        "num_predict": 1200,
        "num_ctx": 8192
    }
)

result = response["message"]["content"]

print("\n========== MODEL RESPONSE ==========\n")

try:
    print(json.dumps(json.loads(result), indent=4))
except json.JSONDecodeError:
    print(result)