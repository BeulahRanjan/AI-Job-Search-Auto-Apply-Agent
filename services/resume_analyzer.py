import json
import ollama


class ResumeAnalyzer:

    def __init__(self, model="llama3.2:1b"):
        self.model = model

    def analyze(self, resume_text):

        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text is empty.")

        prompt = f"""
You are a careful resume information extraction system.

Extract information ONLY from the resume provided below.
Do not invent, assume, or fill in missing information.

Return one valid JSON object with exactly this structure:

{{
    "name": "",
    "email": "",
    "phone": "",
    "education": [],
    "skills": {{
        "programming_languages": [],
        "frameworks_and_libraries": [],
        "databases": [],
        "developer_tools": [],
        "computer_science_concepts": []
    }},
    "experience_level": "",
    "work_experience": [],
    "projects": [],
    "achievements": [],
    "preferred_roles": []
}}

Rules:

1. Preserve exact degree names, institution names, dates and CGPA.
2. Do not confuse enrollment dates with graduation dates.
3. Include only skills explicitly supported by the resume.
4. Categorize skills correctly.
5. Include all listed projects and their technologies.
6. Include internships and employment, preserving their actual
   company names. Never replace a missing company name with
   "Startup" or another generic name.
7. Internships and personal projects do not automatically mean
   full-time professional experience.
8. Use "fresher" if there is no full-time professional experience.
9. Do not invent salary, experience duration or job preferences.
10. Use empty strings or empty arrays for unavailable information.
11. Return JSON only. Do not include Markdown or explanations.

RESUME TEXT:

{resume_text}
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            format="json"
        )

        result = response["message"]["content"]

        try:
            profile = json.loads(result)

        except json.JSONDecodeError as error:
            raise ValueError(
                "The AI returned invalid JSON."
            ) from error

        if not isinstance(profile, dict):
            raise ValueError("Resume profile must be a JSON object.")

        return profile