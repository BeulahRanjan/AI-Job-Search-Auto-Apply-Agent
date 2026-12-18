
import ollama
import json

class ResumeAnalyzer:

    def __init__(self, model="llama3.2:1b"):
        self.model = model

    def analyze(self, resume_text):

        prompt = f"""
        You are an expert recruitment and resume analysis assistant.

        Analyze the following resume and extract information.

        Return ONLY valid JSON with this structure:

        {{
            "name": "",
            "email": "",
            "phone": "",
            "education": [],
            "skills": [],
            "experience_level": "",
            "work_experience": [],
            "projects": [],
            "preferred_roles": []
        }}


Instructions:

1. Extract information strictly from the supplied resume.
2. Never invent skills, education details, dates,
   companies, projects or experience.
3. Preserve the exact graduation year and CGPA.
4. Separate technical skills into:
   - programming_languages
   - frameworks_and_libraries
   - databases
   - developer_tools
   - computer_science_concepts
5. Include all projects mentioned in the resume.
6. Include all internship and employment details.
7. Do not classify someone as experienced merely
   because they have completed internships or projects.
8. Use "fresher" if the candidate has no full-time
   professional experience.
9. Do not replace an unavailable company name with
   a generic name.
10. Use empty strings or arrays for unavailable data.
11. Do not confuse academic enrollment years with
    graduation years.
12. Return valid JSON only.


        RESUME:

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
            return json.loads(result)

        except json.JSONDecodeError:
            raise ValueError(
                "The AI returned invalid JSON."
            )