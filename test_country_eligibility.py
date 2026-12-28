from services.job_eligibility import JobEligibility

checker = JobEligibility()

test_jobs = [
    {
        "company": "Indian Company",
        "title": "Junior Software Engineer",
        "location": "Pune, India",
        "salary": "INR 25,000 per month",
        "description": "No experience required."
    },
    {
        "company": "German Company",
        "title": "Junior Software Engineer",
        "location": "Berlin, Germany",
        "salary": "EUR 45,000 per year",
        "description": "No experience required."
    },
    {
        "company": "German Company",
        "title": "Junior Software Engineer",
        "location": "Munich, Germany",
        "salary": None,
        "description": "No experience required."
    }
]

for job in test_jobs:

    result = checker.evaluate_job(job)

    print("\nCompany:", result["company"])
    print("Country:", result["country"])
    print("Salary:", result["salary"]["status"])
    print("Decision:", result["decision"])