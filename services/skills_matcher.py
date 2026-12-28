
import json
import re
from pathlib import Path
from html import unescape


INPUT_FILE = Path("data/discovered_jobs.json")
OUTPUT_FILE = Path("data/job_skill_matches.json")
RESUME_PROFILE_FILE = Path("data/resume_profile.json")
WORKING_SKILL_ADDITIONS = [
    "C#",
    ".NET",
    "Entity Framework Core",
    "Tailwind CSS"
]

LIMITED_EXPOSURE_SKILLS = [
    "React Native",
    "Swagger"
]

LEARNING_SKILLS = [
    "Python",
    "LangGraph",
    "Ollama",
    "Playwright",
    "SQLite",
    "RAG",
    "Embeddings",
    "Vector databases"
]


# Only include skills whose status has been established.
# Update these lists if your resume or experience changes.


SKILL_PROFILE = {
    "working": [
        "Java",
        "C#",
        "JavaScript",
        "React.js",
        "Node.js",
        "Express.js",
        ".NET",
        "Entity Framework Core",
        "Tailwind CSS",
        "REST APIs",
        "MongoDB",
        "MySQL"
    ],

    "limited_exposure": [
        "React Native",
        "Swagger"
    ],

    "learning": [
        "Python",
        "LangGraph",
        "Ollama",
        "Playwright",
        "SQLite",
        "RAG",
        "Embeddings",
        "Vector databases"
    ]
}



# Skill names and common alternatives used in job descriptions.
SKILL_KEYWORDS = {
    "Java": [r"\bjava\b"],
    "C#": [r"\bc#\b", r"\bc sharp\b"],
    "JavaScript": [r"\bjavascript\b", r"\bjs\b"],
    "TypeScript": [r"\btypescript\b"],
    "Python": [r"\bpython\b"],
    "React.js": [r"\breact(?:\.js)?\b"],
    "React Native": [r"\breact native\b"],
    "Node.js": [r"\bnode(?:\.js)?\b", r"\bnodejs\b"],
    "Express.js": [r"\bexpress(?:\.js)?\b"],
    ".NET": [r"\.net\b", r"\bdotnet\b"],
    "Entity Framework Core": [
        r"\bentity framework(?: core)?\b",
        r"\bef core\b"
    ],
    "LINQ": [r"\blinq\b"],
    "Tailwind CSS": [r"\btailwind(?: css)?\b"],
    "REST APIs": [r"\brest(?:ful)? apis?\b", r"\brestful\b"],
    "MongoDB": [r"\bmongodb\b"],
    "MySQL": [r"\bmysql\b"],
    "SQL": [r"\bsql\b"],
    "PostgreSQL": [r"\bpostgres(?:ql)?\b"],
    "SQL Server": [r"\bsql server\b"],
    "Redis": [r"\bredis\b"],
    "Go": [r"\bgolang\b", r"\bgo language\b"],
    "Kubernetes": [r"\bkubernetes\b", r"\bk8s\b"],
    "Docker": [r"\bdocker\b"],
    "AWS": [r"\baws\b", r"\bamazon web services\b"],
    "Azure": [r"\bazure\b"],
    "GCP": [r"\bgcp\b", r"\bgoogle cloud\b"],
    "Kafka": [r"\bkafka\b"],
    "Terraform": [r"\bterraform\b"],
    "PySpark": [r"\bpyspark\b"],
    "Spark": [r"\bapache spark\b", r"\bspark\b"],
    "Airflow": [r"\bairflow\b"],
    "LLMs": [
        r"\bllm\b",
        r"\blarge language models?\b"
    ],
    "RAG": [r"\brag\b", r"\bretrieval augmented generation\b"],
    "Vector databases": [
        r"\bvector databases?\b",
        r"\bvector search\b"
    ],
    "Embeddings": [r"\bembeddings?\b"],
    "LangChain": [r"\blangchain\b"],
    "LangGraph": [r"\blanggraph\b"],
    "Ollama": [r"\bollama\b"],
    "Playwright": [r"\bplaywright\b"],
    "CI/CD": [r"\bci/?cd\b", r"\bcontinuous integration\b"]
}


class SkillsMatcher:

    def __init__(self):
        self.profile = self.load_skill_profile()

    def load_skill_profile(self):

        if not RESUME_PROFILE_FILE.exists():
            raise FileNotFoundError(
                f"Resume profile not found: {RESUME_PROFILE_FILE}. "
                "Run test_analyzer.py first."
            )

        with open(
            RESUME_PROFILE_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            resume = json.load(file)

        resume_skills = resume.get("skills", {})

        # Collect skills from the resume's technical skill categories.
        working = []

        categories = [
            "programming_languages",
            "frameworks_and_libraries",
            "databases"
        ]

        for category in categories:
            working.extend(resume_skills.get(category, []))

        # REST APIs are also a working skill from the resume.
        working.extend(
            skill
            for skill in resume_skills.get(
                "computer_science_concepts", []
            )
            if skill.lower() == "rest apis"
        )

        # Retain previously established working skills.
        working.extend(WORKING_SKILL_ADDITIONS)

        return {
            "working": list(dict.fromkeys(working)),
            "limited_exposure": LIMITED_EXPOSURE_SKILLS.copy(),
            "learning": LEARNING_SKILLS.copy()
        }

    def extract_section(self, description, heading):

        text = unescape(description or "")

        pattern = (
            rf"<h[1-6][^>]*>\s*{re.escape(heading)}"
            rf"\s*</h[1-6]>(.*?)(?=<h[1-6]\b|$)"
        )

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE | re.DOTALL
        )

        if not match:
            return ""

        section = match.group(1)

        section = re.sub(
            r"</li\s*>",
            "\n",
            section,
            flags=re.IGNORECASE
        )

        section = re.sub(r"<[^>]+>", " ", section)
        section = unescape(section)
        section = re.sub(r"\s+", " ", section)

        return section.strip()


    def detect_skills(self, text):

        detected = []

        for skill, patterns in SKILL_KEYWORDS.items():

            if any(
                re.search(pattern, text, re.IGNORECASE)
                for pattern in patterns
            ):
                detected.append(skill)

        return detected


    def detect_required_skills(self, description):

        text = re.sub(r"<[^>]+>", " ", description or "")
        text = re.sub(r"\s+", " ", text).lower()

        detected = []

        for skill, patterns in SKILL_KEYWORDS.items():

            if any(
                re.search(pattern, text)
                for pattern in patterns
            ):
                detected.append(skill)

        return detected


    def match_job(self, job):

        description = job.get("description", "")



        if not description.strip():
            print(
                f"WARNING: No description found for "
                f"{job.get('company')} - {job.get('title')}"
            )

        # Extract explicit requirement sections.
        required_text = self.extract_section(
            description,
            "What you'll bring"
        )

        preferred_text = self.extract_section(
            description,
            "Preferred qualifications"
        )

        required_skills = self.detect_skills(required_text)
        preferred_skills = self.detect_skills(preferred_text)

        working = set(self.profile["working"])
        limited = set(self.profile["limited_exposure"])
        learning = set(self.profile["learning"])

        def classify(skills):

            matched = []
            limited_matches = []
            learning_matches = []
            missing = []

            for skill in skills:

                if skill in working:
                    matched.append(skill)

                elif skill in limited:
                    limited_matches.append(skill)

                elif skill in learning:
                    learning_matches.append(skill)

                else:
                    missing.append(skill)

            return {
                "matched": matched,
                "limited": limited_matches,
                "learning": learning_matches,
                "missing": missing
            }

        required_result = classify(required_skills)
        preferred_result = classify(preferred_skills)

        total = len(required_skills)

        if total == 0:
            match_percentage = None
        else:
            match_percentage = round(
                len(required_result["matched"]) / total * 100,
                2
            )

        return {
            "company": job.get("company"),
            "title": job.get("title"),
            "location": job.get("location"),
            "url": job.get("url"),

            "required_skills_detected": required_skills,
            "matched_skills": required_result["matched"],
            "limited_exposure": required_result["limited"],
            "currently_learning": required_result["learning"],
            "missing_skills": required_result["missing"],

            "preferred_skills_detected": preferred_skills,
            "preferred_skills_matched": preferred_result["matched"],
            "preferred_skills_missing": preferred_result["missing"],

            "match_percentage": match_percentage
        }


    def run(self):

        if not INPUT_FILE.exists():

            print(f"Input file not found: {INPUT_FILE}")
            return

        with open(
            INPUT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        jobs = data.get("jobs", [])

        results = []

        print("\n========== SKILLS MATCHING ==========\n")

        for job in jobs:

            result = self.match_job(job)
            results.append(result)

            percentage = result["match_percentage"]

            print(
                f"{result['company']} | {result['title']}"
            )

            print(
                f"Matched: {result['matched_skills']}"
            )

            print(
                f"Learning: {result['currently_learning']}"
            )

            print(
                f"Missing: {result['missing_skills']}"
            )

            print(
                f"Match percentage: "
                f"{percentage if percentage is not None else 'Unknown'}"
            )

            print("-" * 60)

        output = {
            "total_jobs_analyzed": len(results),
            "jobs": results
        }

        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                output,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nSaved results to: {OUTPUT_FILE}"
        )


if __name__ == "__main__":

    matcher = SkillsMatcher()
    matcher.run()
