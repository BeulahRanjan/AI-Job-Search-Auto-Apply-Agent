
from services.job_sources import JobDiscovery

discovery = JobDiscovery()

jobs = discovery.fetch_lever_jobs("meesho")

for job in jobs:

    if "Software Development Engineer III" in job["title"]:

        description = job["description"]

        print("\n" + "=" * 60)
        print("TITLE:", job["title"])
        print("DESCRIPTION LENGTH:", len(description))

        print(
            "Contains experience requirement:",
            "5-8 years" in description or "4 to 7 years" in description
        )

        print(
            "Contains Spark:",
            "Spark" in description
        )

        print(
            "Contains Kubernetes:",
            "Kubernetes" in description
        )

        print("\nDESCRIPTION PREVIEW:")
        print(description[:2500])
