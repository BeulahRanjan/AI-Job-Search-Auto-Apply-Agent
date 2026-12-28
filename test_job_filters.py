
from services.job_sources import JobDiscovery

discovery = JobDiscovery()

print("\n========== TITLE TESTS ==========\n")

titles = [
    "Software Engineer",
    "Junior Software Engineer",
    "Associate Software Engineer",
    "Software Engineer Intern",
    "SDE 1",
    "SDE 2",
    "Senior Software Engineer",
    "Enterprise Applications Developer, Enterprise AI",
    "Product Manager",
    "Frontend Developer",
    "Graduate Engineer Trainee"
]

for title in titles:
    print(
        f"{title:55} "
        f"{discovery.is_relevant_title(title)}"
    )


print("\n========== LOCATION TESTS ==========\n")

locations = [
    {"location": "Pune, India"},
    {"location": "Bengaluru, Karnataka"},
    {"location": "Hyderabad, India"},
    {"location": "Remote - India"},
    {"location": "India (Remote)"},
    {"location": "Remote - US"},
    {"location": "London, UK"},
    {"location": "Bhubaneswar, Odisha"}
]

for job in locations:
    print(
        f"{job['location']:35} "
        f"{discovery.is_preferred_location(job)}"
    )
