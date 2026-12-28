
import re


class ResumeProfileBuilder:

    def build(self, resume_text):

        lines = [
            line.strip()
            for line in resume_text.splitlines()
            if line.strip()
        ]
        def clean_text(text):
            text = re.sub(r"(?<=\w)-\s+(?=[a-z])", "", text)
            text = re.sub(r"\s+", " ", text)
            return text.strip()

        def section_lines(start, end=None):
            try:
                start_index = lines.index(start)
            except ValueError:
                return []

            if end:
                try:
                    end_index = lines.index(end, start_index + 1)
                except ValueError:
                    end_index = len(lines)
            else:
                end_index = len(lines)

            return lines[start_index + 1:end_index]

        # ------------------------------------------
        # CONTACT INFORMATION
        # ------------------------------------------

        name = lines[0] if lines else ""

        email = ""
        phone = ""

        for line in lines[:15]:
            if re.search(r"[\w.+-]+@[\w.-]+\.\w+", line):
                email = re.search(
                    r"[\w.+-]+@[\w.-]+\.\w+", line
                ).group()

            if re.search(r"\+?\d[\d\s-]{8,}\d", line):
                phone = re.search(
                    r"\+?\d[\d\s-]{8,}\d", line
                ).group().strip()

        # ------------------------------------------
        # EDUCATION
        # ------------------------------------------

        education_lines = section_lines("Education", "Projects")

        education = []

        i = 0

        while i < len(education_lines):

            year = education_lines[i]

            if not re.fullmatch(r"\d{4}(?:-\d{4})?", year):
                i += 1
                continue

            if i + 3 >= len(education_lines):
                break

            degree = education_lines[i + 1]
            institute = education_lines[i + 2]
            score = education_lines[i + 3]

            record = {
                "degree": degree,
                "institute": institute,
                "duration": year,
                "graduation_year": (
                    int(year.split("-")[-1])
                    if "-" in year
                    else int(year)
                )
            }

            if "/10" in score:
                record["cgpa"] = score
            else:
                record["percentage"] = score

            education.append(record)
            i += 4

        # ------------------------------------------
        # PROJECTS
        # ------------------------------------------

        project_lines = section_lines("Projects", "Experience")

        projects = []
        current_project = None

        date_pattern = re.compile(
            r"^(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|"
            r"Oct|Nov|Dec)\s+\d{4}\s*-\s*(?:Present|"
            r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|"
            r"Oct|Nov|Dec)\s+\d{4})$",
            re.IGNORECASE
        )

        for line in project_lines:

            if line.startswith("•"):
                if current_project:
                    projects.append(current_project)

                current_project = {
                    "name": line.lstrip("• ").strip(),
                    "dates": "",
                    "technologies": [],
                    "description": ""
                }

            elif current_project is not None:

                if date_pattern.match(line):
                    current_project["dates"] = line

                elif line.lower() in ("github", "linkedin"):
                    continue

                elif (
                    current_project["dates"]
                    and not current_project["technologies"]
                    and not line.startswith(("–", "-"))
                ):
                    current_project["technologies"] = [
                        skill.strip()
                        for skill in line.split(",")
                    ]

                else:
                    description = line.lstrip("–- ").strip()

                    if description:
                        current_project["description"] = clean_text(
                            current_project["description"] + " " + description
                        )

        if current_project:
            projects.append(current_project)

        # ------------------------------------------
        # WORK EXPERIENCE
        # ------------------------------------------

        experience_lines = section_lines(
            "Experience", "Technical Skills"
        )

        work_experience = []

        if experience_lines:

            company = experience_lines[0].lstrip("• ").strip()
            dates = experience_lines[1]
            role = experience_lines[2]
            location = experience_lines[3]

            description = " ".join(
                line.lstrip("–- ").strip()
                for line in experience_lines[4:]
            )

            work_experience.append({
                "company": company,
                "dates": dates,
                "role": role,
                "location": location,
                "description": description
            })

        # ------------------------------------------
        # TECHNICAL SKILLS
        # ------------------------------------------

        skill_lines = section_lines(
            "Technical Skills", "Achievements"
        )

        skills = {
            "programming_languages": [],
            "frameworks_and_libraries": [],
            "databases": [],
            "developer_tools": [],
            "computer_science_concepts": []
        }

        category_mapping = {
            "Programming Languages": "programming_languages",
            "Frameworks & Technologies": "frameworks_and_libraries",
            "Databases": "databases",
            "Tools": "developer_tools",
            "Core CS Concepts": "computer_science_concepts",
            "Concepts": "computer_science_concepts"
        }

        for line in skill_lines:

            if ":" not in line:
                continue

            category, values = line.split(":", 1)
            category = category.lstrip("• ").strip()

            key = category_mapping.get(category)

            if key:
                skills[key].extend(
                    item.strip()
                    for item in values.split(",")
                    if item.strip()
                )

        # Remove duplicate skills while preserving order.
        for category in skills:
            skills[category] = list(
                dict.fromkeys(skills[category])
            )

        # ------------------------------------------
        # ACHIEVEMENTS
        # ------------------------------------------

        
        achievement_lines = section_lines("Achievements")
        achievements = []

        for line in achievement_lines:
            if line.startswith("•"):
                achievements.append(line.lstrip("• ").strip())
            elif achievements:
                achievements[-1] += " " + line.strip()

        achievements = [
            clean_text(item) for item in achievements
        ]

        # ------------------------------------------
        # FINAL PROFILE
        # ------------------------------------------

        profile = {
            "name": name,
            "email": email,
            "phone": phone,
            "education": education,
            "skills": skills,
            "experience_level": "fresher",
            "work_experience": work_experience,
            "projects": projects,
            "achievements": achievements,
            "preferred_roles": []
        }

        self.validate(profile)

        return profile

    @staticmethod
    def validate(profile):

        if not profile["name"]:
            raise ValueError("Resume name is missing.")

        if not profile["education"]:
            raise ValueError("Education extraction failed.")

        if not profile["skills"]["programming_languages"]:
            raise ValueError("Programming skills extraction failed.")

        if not profile["projects"]:
            raise ValueError("Project extraction failed.")

        if not profile["work_experience"]:
            raise ValueError("Work experience extraction failed.")

