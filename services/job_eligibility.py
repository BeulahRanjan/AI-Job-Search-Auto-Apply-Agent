
import json
import re
from pathlib import Path


INPUT_FILE = Path("data/discovered_jobs.json")
OUTPUT_FILE = Path("data/job_eligibility.json")

MINIMUM_MONTHLY_SALARY = 15000


class JobEligibility:

    def __init__(self):
        self.minimum_salary = MINIMUM_MONTHLY_SALARY

    # ------------------------------------------
    # Extract experience requirements
    # ------------------------------------------


    
    def extract_experience(self, description):

        import html

        text = html.unescape(description or "")
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).lower()

        pattern = (
            r"(?<![\d\-–—])"
            r"(?P<low>\d{1,2})"
            r"(?:\s*(?:-|–|—|to)\s*(?P<high>\d{1,2})|\s*\+)?"
            r"\s*years?"
        )

        context_keywords = [
            "experience", "experienced", "professional",
            "software", "engineering", "engineer",
            "backend", "infrastructure", "platform",
            "production", "security", "development",
            "developer", "data", "cloud", "devops",
            "sre", "building", "working", "relevant",
            "hands-on", "hands on", "distributed systems"
        ]

        candidates = []

        for match in re.finditer(pattern, text):

            minimum_years = int(match.group("low"))
            maximum_years = match.group("high")

            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 120)

            context = text[start:end]

            if not any(
                keyword in context
                for keyword in context_keywords
            ):
                continue

            if maximum_years:
                requirement = (
                    f"{minimum_years}-{int(maximum_years)} years"
                )

            elif "+" in match.group():
                requirement = f"{minimum_years}+ years"

            else:
                requirement = f"{minimum_years} years"

            candidates.append({
                "minimum_years": minimum_years,
                "requirement": requirement,
                "status": "found"
            })

        if not candidates:

            return {
                "minimum_years": None,
                "requirement": "Not clearly specified",
                "status": "not_specified"
            }

        # Use the highest minimum requirement found.
        # For 4-6 years, the minimum is 4, not 6.
        candidates.sort(
            key=lambda item: item["minimum_years"],
            reverse=True
        )

        return candidates[0]


    # ------------------------------------------
    # Detect senior-level positions
    # ------------------------------------------

    def detect_seniority(self, title, description):

        title_text = (title or "").lower()
        description_text = (description or "").lower()


        senior_title_patterns = [
            r"\bsde\s*[- ]?iii\b",
            r"\bsoftware development engineer\s*[- ]?iii\b",
            r"\bsenior\b",
            r"\bstaff\b",
            r"\bprincipal\b",
            r"\blead\b",
            r"\btech(?:nical)?\s+lead\b"
        ]


        for pattern in senior_title_patterns:
            if re.search(pattern, title_text):
                return {
                    "is_senior": True,
                    "reason": f"Senior-level title detected: {title}"
                }

        # Also check explicit role descriptions.
        senior_description_patterns = [
            r"\bas\s+a?\s*senior\s+\w+\s+engineer\b",
            r"\bsenior\s+devops\s+engineer\b",
            r"\brole\s+of\s+senior\s+\w+"
        ]

        for pattern in senior_description_patterns:
            if re.search(pattern, description_text):
                return {
                    "is_senior": True,
                    "reason": "Description explicitly identifies a senior-level role."
                }

        return {
            "is_senior": False,
            "reason": "No clear senior-level designation detected."
        }


    # ------------------------------------------
    # Check salary information
    # ------------------------------------------

    def check_salary(self, salary):

        if salary is None or salary == "":
            return {
                "status": "not_disclosed",
                "raw_salary": salary
            }

        # Salary formats vary between job platforms.
        # Do not guess currency or payment frequency.

        if isinstance(salary, dict):

            salary_text = json.dumps(salary)

        else:
            salary_text = str(salary)

        return {
            "status": "requires_manual_review",
            "raw_salary": salary_text
        }

    # ------------------------------------------
    # Evaluate one job
    # ------------------------------------------

    def evaluate_job(self, job):

        description = job.get("description", "")
        title = job.get("title", "")

        experience = self.extract_experience(description)

        seniority = self.detect_seniority(
            title,
            description
        )

        salary = self.check_salary(
            job.get("salary")
        )

        reasons = []

        minimum_years = experience["minimum_years"]

        if seniority["is_senior"]:

            experience_status = "likely_exceeds_fresher_profile"

            reasons.append(
                seniority["reason"]
            )

        elif minimum_years is None:

            experience_status = "unclear"

            reasons.append(
                "Experience requirement was not clearly identified."
            )

        elif minimum_years >= 2:

            experience_status = "likely_exceeds_fresher_profile"

            reasons.append(
                f"Requires at least {minimum_years} years of experience."
            )

        elif minimum_years >= 1:

            experience_status = "potential_experience_gap"

            reasons.append(
                f"Requires at least {minimum_years} year(s) of experience. "
                "Review whether the employer accepts equivalent project "
                "or internship experience."
            )

        else:

            experience_status = "potentially_eligible"

            reasons.append(
                "No minimum professional experience above zero was detected."
            )

        if salary["status"] == "not_disclosed":

            reasons.append(
                "Salary is not disclosed. The ₹15,000/month minimum "
                "cannot be verified."
            )

        else:

            reasons.append(
                "Salary information needs manual verification."
            )

        # Conservative decision rules.
        if experience_status == "likely_exceeds_fresher_profile":

            decision = "exclude"

        else:

            decision = "manual_review"

        return {
            "company": job.get("company"),
            "title": job.get("title"),
            "location": job.get("location"),
            "url": job.get("url"),

            "experience_requirement": experience,
            "experience_status": experience_status,

            "salary": salary,

            "decision": decision,
            "reasons": reasons,
            "seniority": seniority,
        }

    # ------------------------------------------
    # Process all discovered jobs
    # ------------------------------------------

    def run(self):

        if not INPUT_FILE.exists():

            print("Job discovery file not found.")
            print(f"Expected: {INPUT_FILE}")
            return

        with open(INPUT_FILE, "r", encoding="utf-8") as file:

            data = json.load(file)

        jobs = data.get("jobs", [])

        results = []

        print("\n========== JOB ELIGIBILITY ==========\n")

        for job in jobs:

            result = self.evaluate_job(job)
            results.append(result)

            print(
                f"{result['company']} | {result['title']}"
            )

            print(
                f"Experience: "
                f"{result['experience_requirement']['requirement']}"
            )

            print(
                f"Decision: {result['decision']}"
            )

            print("-" * 60)

        output = {
            "total_jobs_evaluated": len(results),

            "eligible": sum(
                1 for job in results
                if job["decision"] == "eligible"
            ),

            "manual_review": sum(
                1 for job in results
                if job["decision"] == "manual_review"
            ),

            "excluded": sum(
                1 for job in results
                if job["decision"] == "exclude"
            ),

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

        print("\n========== SUMMARY ==========")

        print(f"Total evaluated: {output['total_jobs_evaluated']}")
        print(f"Manual review: {output['manual_review']}")
        print(f"Excluded: {output['excluded']}")
        print(f"Eligible: {output['eligible']}")

        print(f"\nSaved results to: {OUTPUT_FILE}")


if __name__ == "__main__":

    eligibility = JobEligibility()
    eligibility.run()
