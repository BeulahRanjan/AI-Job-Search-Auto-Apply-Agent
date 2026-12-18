
from services.job_eligibility import JobEligibility

checker = JobEligibility()

test_titles = [
    "Software Development Engineer III Data",
    "Software Development Engineer III DevOps",
    "Software Engineer - 1 (Backend)",
    "Software Engineer - 2 (Backend)",
    "Junior Software Developer",
    "Senior Backend Engineer",
    "Graduate Engineer Trainee"
]

for title in test_titles:

    result = checker.detect_seniority(title, "")

    print(
        f"{title:55} | Senior: {result['is_senior']}"
    )
