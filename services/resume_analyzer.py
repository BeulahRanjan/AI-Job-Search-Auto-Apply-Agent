import json
import ollama


class ResumeAnalyzer:

    def __init__(self, model="llama3.2:1b"):
        self.model = model

    def analyze(self, resume_text):

        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text is empty.")

        prompt = f"""
Extract information from this resume.

Return valid JSON only, using this exact structure:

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
    "experience_level": "fresher",
    "work_experience": [],
    "projects": [],
    "achievements": [],
    "preferred_roles": []
}}

EXTRACTION RULES:

EDUCATION:
Extract each qualification as a separate object.
Use keys: degree, institute, duration, graduation_year,
cgpa, percentage.
Do not mix school percentages with university CGPA.

SKILLS:
Use only the Technical Skills section.
Do not add programming languages found only in project descriptions.
MongoDB belongs under databases and frameworks_and_libraries.
SQL belongs under programming_languages.
Do not invent skills.

WORK EXPERIENCE:
Extract each internship as an object with:
role, company, location, dates, description.
Company and location are separate fields.
"Startup" is the company; "Remote" is the location.

PROJECTS:
Extract every project as an object with:
name, dates, technologies, description.
Use the technologies listed under each project.
Do not omit projects.

EXPERIENCE:
Use "fresher" when there is no full-time professional employment.
An internship does not make someone an experienced full-time employee.

ACHIEVEMENTS:
Extract the achievements explicitly mentioned.

PREFERRED ROLES:
Return an empty array if the resume does not state them.

GENERAL:
Never invent information.
Use empty strings or arrays when information is unavailable.
Preserve exact dates, institution names and scores.

RESUME:

{resume_text}
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            format="json",
            options={
                "temperature": 0,
                "num_predict": 1800,
                "num_ctx": 8192
            }
        )

        try:
            profile = json.loads(
                response["message"]["content"]
            )
            print("\nDEBUG - Raw Ollama response:")
            print(json.dumps(profile, indent=2, ensure_ascii=False))
        except json.JSONDecodeError as error:
            raise ValueError(
                "Ollama returned invalid JSON."
            ) from error

        # Basic validation
        if not isinstance(profile, dict):
            raise ValueError("Invalid resume profile.")

        if not profile.get("name"):
            raise ValueError("Resume name is missing.")

        if not profile.get("education"):
            raise ValueError("Education extraction failed.")

        if not profile.get("skills"):
            raise ValueError("Skills extraction failed.")

        if not profile.get("projects"):
            raise ValueError("Project extraction failed.")

        return profile