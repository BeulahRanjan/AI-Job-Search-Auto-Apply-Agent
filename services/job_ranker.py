
import json
from pathlib import Path


ELIGIBILITY_FILE = Path("data/job_eligibility.json")
SKILLS_FILE = Path("data/job_skill_matches.json")
OUTPUT_FILE = Path("data/ranked_jobs.json")


# Your confirmed location preferences
PREFERRED_LOCATIONS = [
    "bhubaneswar",
    "pune",
    "bengaluru",
    "bangalore",
    "hyderabad"
]


class JobRanker:

    def load_json(self, file_path):

        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    # ------------------------------------------
    # LOCATION CHECK
    # ------------------------------------------

    def check_location(self, location):

        location = (location or "").lower()

        # Remote must explicitly include India.
        if "remote" in location and "india" in location:
            return {
                "status": "matched",
                "reason": "Remote role explicitly open to India."
            }

        # A job with multiple locations is acceptable
        # if at least one is among the preferred locations.
        for preferred in PREFERRED_LOCATIONS:

            if preferred in location:

                return {
                    "status": "matched",
                    "reason": f"Preferred location found: {preferred}."
                }

        return {
            "status": "not_matched",
            "reason": "No preferred location found."
        }

    # ------------------------------------------
    # COMBINE AND EVALUATE ONE JOB
    # ------------------------------------------

    def evaluate_job(self, eligibility, skills):

        location_result = self.check_location(
            eligibility.get("location")
        )

        experience = eligibility.get(
            "experience_requirement", {}
        )

        experience_status = eligibility.get(
            "experience_status", "unclear"
        )

        salary = eligibility.get("salary", {})
        salary_status = salary.get("status", "unknown")

        matched_skills = skills.get("matched_skills", [])
        missing_skills = skills.get("missing_skills", [])
        learning_skills = skills.get("currently_learning", [])
        limited_skills = skills.get("limited_exposure", [])

        match_percentage = skills.get("match_percentage")

        reasons = []

        # Location assessment
        if location_result["status"] != "matched":
            reasons.append(location_result["reason"])

        # Experience assessment
        if experience_status == "likely_exceeds_fresher_profile":
            reasons.append(
                "Experience requirement exceeds the fresher profile."
            )

        elif experience_status == "potential_experience_gap":
            reasons.append(
                "Experience requirement needs manual verification."
            )

        elif experience_status == "unclear":
            reasons.append(
                "Experience requirement could not be verified."
            )

        # Salary assessment
        if salary_status == "disclosed_below_minimum":
            reasons.append(
                "Disclosed salary is below ₹15,000 per month."
            )

        elif salary_status == "not_disclosed":
            reasons.append(
                "Salary is undisclosed. Minimum salary cannot be verified."
            )

        elif salary_status != "disclosed_meets_minimum":
            reasons.append(
                "Salary needs manual verification."
            )

        # Skills assessment
        if matched_skills:
            reasons.append(
                f"Matching skills: {', '.join(matched_skills)}."
            )

        if missing_skills:
            reasons.append(
                f"Missing skills: {', '.join(missing_skills)}."
            )

        if learning_skills:
            reasons.append(
                f"Skills currently being learned: "
                f"{', '.join(learning_skills)}."
            )

        # --------------------------------------
        # FINAL DECISION
        # --------------------------------------

        if location_result["status"] != "matched":

            decision = "exclude"

        elif experience_status == "likely_exceeds_fresher_profile":

            decision = "exclude"

        elif salary_status == "disclosed_below_minimum":

            decision = "exclude"

        elif (
            experience_status == "potentially_eligible"
            and salary_status == "disclosed_meets_minimum"
        ):

            decision = "eligible"

        else:

            decision = "manual_review"

        # --------------------------------------
        # REVIEW PRIORITY
        # --------------------------------------

        if decision == "exclude":

            priority = "not_applicable"

        elif match_percentage is None:

            priority = "unknown"

        elif match_percentage >= 40:

            priority = "high"

        elif match_percentage >= 20:

            priority = "medium"

        else:

            priority = "low"

        return {
            "company": eligibility.get("company"),
            "title": eligibility.get("title"),
            "location": eligibility.get("location"),
            "url": eligibility.get("url"),

            "location_status": location_result["status"],
            "experience_requirement": experience,
            "experience_status": experience_status,
            "seniority": eligibility.get("seniority", {}),

            "salary_status": salary_status,
            "salary_details": salary.get("raw_salary"),

            "matched_skills": matched_skills,
            "limited_exposure": limited_skills,
            "currently_learning": learning_skills,
            "missing_skills": missing_skills,

            "skills_match_percentage": match_percentage,
            "review_priority": priority,

            "decision": decision,
            "reasons": reasons
        }

    # ------------------------------------------
    # RUN COMPLETE RANKING
    # ------------------------------------------

    def run(self):

        eligibility_data = self.load_json(
            ELIGIBILITY_FILE
        )

        skills_data = self.load_json(
            SKILLS_FILE
        )

        eligibility_jobs = eligibility_data.get("jobs", [])
        skills_jobs = skills_data.get("jobs", [])

        # Match the two outputs using their job URLs.
        skills_lookup = {
            job.get("url"): job
            for job in skills_jobs
            if job.get("url")
        }

        results = []

        print("\n========== JOB RANKING ==========\n")

        for job in eligibility_jobs:

            url = job.get("url")
            skill_result = skills_lookup.get(url)

            if not skill_result:
                print(
                    f"WARNING: No skills result for "
                    f"{job.get('company')} - {job.get('title')}"
                )
                continue

            result = self.evaluate_job(
                job,
                skill_result
            )

            results.append(result)

        # Put jobs needing attention first.
        decision_order = {
            "eligible": 0,
            "manual_review": 1,
            "exclude": 2
        }

        priority_order = {
            "high": 0,
            "medium": 1,
            "low": 2,
            "unknown": 3,
            "not_applicable": 4
        }

        results.sort(
            key=lambda job: (
                decision_order[job["decision"]],
                priority_order[job["review_priority"]],
                -(job["skills_match_percentage"] or 0)
            )
        )

        for index, job in enumerate(results, start=1):

            print(f"\n{index}. {job['company']} | {job['title']}")
            print(f"Location: {job['location']}")
            print(f"Experience: {job['experience_requirement']['requirement']}")
            print(f"Salary: {job['salary_status']}")
            print(f"Skills match: {job['skills_match_percentage']}")
            print(f"Priority: {job['review_priority']}")
            print(f"Decision: {job['decision']}")

        output = {
            "total_jobs": len(results),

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

        print("\n========== FINAL SUMMARY ==========")
        print(f"Total jobs: {output['total_jobs']}")
        print(f"Eligible: {output['eligible']}")
        print(f"Manual review: {output['manual_review']}")
        print(f"Excluded: {output['excluded']}")

        print(f"\nResults saved to: {OUTPUT_FILE}")


if __name__ == "__main__":

    ranker = JobRanker()
    ranker.run()
