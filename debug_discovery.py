
from services.job_sources import JobDiscovery

discovery = JobDiscovery()

jobs = discovery.discover_jobs()

print("\n========== SAMPLE JOB DATA ==========\n")

for source in ["Greenhouse", "Lever", "Ashby"]:

    print(f"\n--- {source} ---")

    source_jobs = [
        job for job in jobs
        if job.get("source") == source
    ]

    for job in source_jobs[:5]:

        print("\nTitle:", repr(job.get("title")))
        print("Location:", repr(job.get("location")))
        print("Workplace:", repr(job.get("workplace_type")))

        print(
            "Title match:",
            discovery.is_relevant_title(job.get("title", ""))
        )

        print(
            "Location match:",
            discovery.is_preferred_location(job)
        )


print("\n========== POSSIBLE MATCHES ==========\n")

count = 0

for job in jobs:

    if discovery.is_relevant_title(job.get("title", "")):

        print(
            job.get("source"),
            "|",
            job.get("company"),
            "|",
            job.get("title"),
            "|",
            repr(job.get("location")),
            "|",
            repr(job.get("workplace_type"))
        )

        count += 1

        if count >= 25:
            break

print("\nTotal title matches:", count)
