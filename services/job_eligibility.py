
import json
import re
import html
from pathlib import Path
from config import (
    INDIA_JOB_PREFERENCES,
    GERMANY_JOB_PREFERENCES
)


INPUT_FILE = Path("data/discovered_jobs.json")
OUTPUT_FILE = Path("data/job_eligibility.json")




class JobEligibility:

    def __init__(self):
        self.minimum_salary = (
            INDIA_JOB_PREFERENCES["minimum_monthly_salary"]
        )

    def detect_country(self, job):

        country = str(job.get("country") or "").lower()
        location = str(job.get("location") or "").lower()
        source = str(job.get("source") or "").lower()

        combined = f"{country} {location} {source}"

        german_locations = [
            "germany", "deutschland",
            "berlin", "munich", "münchen",
            "hamburg", "frankfurt", "stuttgart",
            "cologne", "köln", "dusseldorf",
            "düsseldorf", "leipzig", "dresden",
            "hannover", "nuremberg", "nürnberg"
        ]

        indian_locations = [
            "india", "bhubaneswar", "pune",
            "bengaluru", "bangalore", "hyderabad",
            "mumbai", "delhi", "chennai",
            "kolkata", "gurgaon", "noida"
        ]

        if "germany" in combined or "deutschland" in combined:
            return "Germany"

        if any(city in combined for city in german_locations):
            return "Germany"

        if any(city in combined for city in indian_locations):
            return "India"

        return "Unknown"

    # ------------------------------------------
    # CLEAN JOB DESCRIPTION
    # ------------------------------------------

    def clean_description(self, description):

        text = html.unescape(description or "")

        # Remove script and style content.
        text = re.sub(
            r"<(script|style)\b[^>]*>.*?</\1>",
            " ",
            text,
            flags=re.IGNORECASE | re.DOTALL
        )

        # Remove HTML tags.
        text = re.sub(r"<[^>]+>", " ", text)

        # Normalize whitespace.
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    # ------------------------------------------
    # EXTRACT EXPERIENCE REQUIREMENTS
    # ------------------------------------------

    
    
    def extract_experience(self, description):

        text = (description or "").lower()

        # Explicit zero-experience requirements.
        zero_experience_patterns = [
            r"\bno (?:prior |previous |professional )?experience required\b",
            r"\b0\s*(?:\+|years?|yrs?)\s*(?:of )?(?:relevant )?experience\b",
            r"\b(?:freshers?|graduates?)\s+(?:are\s+)?welcome\b",
            r"\bentry[- ]level\b.*?\bno experience\b"
        ]

        for pattern in zero_experience_patterns:
            if re.search(pattern, text):
                return {
                    "minimum_years": 0,
                    "requirement": "No experience required",
                    "status": "explicitly_zero"
                }

        # Recognize ranges and single-number requirements:
        # 3-5 years of experience
        # 5+ years in IT security
        # 5 years of software engineering
        # 5-9 years in DevOps, platform or security engineering

        year_pattern = re.compile(
            r"(?<![\d\-–—])"
            r"(?P<low>\d{1,2})\s*"
            r"(?:(?:-|–|—|to)\s*\d{1,2}|\+)?\s*"
            r"(?:years?|yrs?)\b",
            re.IGNORECASE
        )

        relevant_context = re.compile(
            r"\b(experience|engineering|security|devops|"
            r"software|data|platform|infrastructure|"
            r"development|audit|privacy|grc|it|"
            r"building|operating|designing|working|"
            r"backend|application|professional|hands-on)\b",
            re.IGNORECASE
        )

        candidates = []

        for match in year_pattern.finditer(text):

            # Inspect the surrounding text to avoid unrelated year references.
            context = text[match.start():match.start() + 140]

            if not relevant_context.search(context):
                continue

            minimum_years = int(match.group("low"))

            if minimum_years > 20:
                continue

            candidates.append({
                "minimum_years": minimum_years,
                "requirement": context[:100].strip(),
                "status": "found"
            })

        if not candidates:
            return {
                "minimum_years": None,
                "requirement": "Not clearly specified",
                "status": "not_specified"
            }

        # Use the highest explicit minimum requirement.
        candidates.sort(
            key=lambda item: item["minimum_years"],
            reverse=True
        )

        return candidates[0]



    # ------------------------------------------
    # DETECT SENIORITY
    # ------------------------------------------

    
    def detect_seniority(self, title, description):

        title_text = (title or "").lower()
        description_text = (description or "").lower()

        senior_title_patterns = [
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
                    "reason": (
                        f"Senior-level title detected: {title}"
                    )
                }

        senior_description_patterns = [
            r"\bas a senior .{0,40}engineer\b",
            r"\bsenior-level position\b",
            r"\brole of senior\b"
        ]

        for pattern in senior_description_patterns:

            if re.search(pattern, description_text):

                return {
                    "is_senior": True,
                    "reason": (
                        "Description explicitly identifies a senior-level role."
                    )
                }

        return {
            "is_senior": False,
            "reason": "No clear senior-level designation detected."
        }


    # ------------------------------------------
    # CHECK SALARY
    # ------------------------------------------

    def check_salary(self, salary, country):

        if salary is None or salary == "":
            return {
                "status": "not_disclosed",
                "raw_salary": salary
            }

    # Germany has no configured personal salary threshold yet.
    # Do not apply the Indian INR threshold to German jobs.
        if country == "Germany":

            return {
                "status": "disclosed_no_threshold",
                "raw_salary": salary
            }

        if country != "India":

            return {
                "status": "requires_manual_review",
                "raw_salary": salary
            }

        if isinstance(salary, dict):

            return {
                "status": "requires_manual_review",
                "raw_salary": salary
            }

        salary_text = str(salary).strip()

        monthly_match = re.search(
            r"(?:₹|INR|Rs\.?)\s*([\d,]+)"
            r"\s*(?:/\s*month|per\s+month|monthly|a\s+month)",
            salary_text,
            re.IGNORECASE
        )

        if monthly_match:

            monthly_amount = int(
                monthly_match.group(1).replace(",", "")
            )

            return {
                "status": (
                    "disclosed_meets_minimum"
                    if monthly_amount >= self.minimum_salary
                    else "disclosed_below_minimum"
                ),
                "raw_salary": salary_text,
                "monthly_amount": monthly_amount
            }

        return {
            "status": "requires_manual_review",
            "raw_salary": salary_text
        }

    # ------------------------------------------
    # EVALUATE ONE JOB
    # ------------------------------------------

    def evaluate_job(self, job):

        description = self.clean_description(
            job.get("description", "")
        )

        title = job.get("title", "")

        experience = self.extract_experience(description)

        seniority = self.detect_seniority(
            title,
            description
        )

        country = self.detect_country(job)

        salary = self.check_salary(
            job.get("salary"),
            country
        )

        reasons = []

        minimum_years = experience["minimum_years"]

        # Experience assessment.
        if seniority["is_senior"]:

            experience_status = "likely_exceeds_fresher_profile"

            reasons.append(seniority["reason"])

        elif minimum_years is None:

            experience_status = "unclear"

            reasons.append(
                "Experience requirement could not be verified."
            )

        elif minimum_years >= 3:

            experience_status = "likely_exceeds_fresher_profile"

            reasons.append(
                f"Requires at least {minimum_years} years of experience."
            )

        elif minimum_years in (1, 2):

            experience_status = "potential_experience_gap"

            reasons.append(
                f"Requires {minimum_years} year(s) of experience. "
                "Manual assessment needed for an entry-level applicant."
            )

        else:

            experience_status = "potentially_eligible"

            reasons.append(
                "No minimum professional experience above zero detected."
            )

        # Salary assessment.
        if salary["status"] == "not_disclosed":

            reasons.append(
                "Salary is undisclosed and needs verification."
            )

        elif salary["status"] == "disclosed_below_minimum":

            reasons.append(
                "Disclosed salary is below ₹15,000 per month."
            )

        elif salary["status"] == "disclosed_meets_minimum":

            reasons.append(
                "Disclosed salary meets the Indian minimum."
            )

        elif salary["status"] == "disclosed_no_threshold":

            reasons.append(
                "German salary disclosed. No personal minimum "
                "salary threshold has been configured for Germany."
            )

        else:

            reasons.append(
                "Salary requires manual verification."
            )

        # Final decision.
        if experience_status == "likely_exceeds_fresher_profile":

            decision = "exclude"

        elif salary["status"] == "disclosed_below_minimum":

            decision = "exclude"
        
        elif country == "Germany":
            decision = "manual_review"

        elif (
            experience_status == "potentially_eligible"
            and salary["status"] == "disclosed_meets_minimum"
        ):

            decision = "eligible"

        else:

            decision = "manual_review"
            
        return {
            "company": job.get("company"),
            "title": title,
            "location": job.get("location"),
            "country": country,
            "url": job.get("url"),
            "experience_requirement": experience,
            "experience_status": experience_status,
            "salary": salary,
            "decision": decision,
            "reasons": reasons,
            "seniority": seniority
        }


    # ------------------------------------------
    # PROCESS ALL DISCOVERED JOBS
    # ------------------------------------------

    def run(self):

        if not INPUT_FILE.exists():

            print("Job discovery file not found.")
            print(f"Expected: {INPUT_FILE}")
            return

        with open(
            INPUT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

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
                f"Experience status: {result['experience_status']}"
            )

            print(
                f"Salary: {result['salary']['status']}"
            )

            print(
                f"Decision: {result['decision']}"
            )

            print("-" * 60)

        output = {
            "total_jobs_evaluated": len(results),

            "eligible": sum(
                job["decision"] == "eligible"
                for job in results
            ),

            "manual_review": sum(
                job["decision"] == "manual_review"
                for job in results
            ),

            "excluded": sum(
                job["decision"] == "exclude"
                for job in results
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
        print(f"Eligible: {output['eligible']}")
        print(f"Manual review: {output['manual_review']}")
        print(f"Excluded: {output['excluded']}")

        print(f"\nSaved results to: {OUTPUT_FILE}")


if __name__ == "__main__":

    eligibility = JobEligibility()
    eligibility.run()
