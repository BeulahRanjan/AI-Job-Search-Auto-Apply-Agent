
import json

def load_jobs(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, dict):
        return data.get("jobs", [])

    if isinstance(data, list):
        return data

    raise ValueError(f"Unexpected JSON structure in {path}")


ranked_jobs = load_jobs("data/ranked_jobs.json")
discovered_jobs = load_jobs("data/discovered_jobs.json")

# Use the original discovered job descriptions.
discovered_by_url = {
    job.get("url"): job
    for job in discovered_jobs
    if isinstance(job, dict) and job.get("url")
}

print("\n========== MANUAL REVIEW JOBS ==========\n")

for job in ranked_jobs:
    if not isinstance(job, dict):
        continue

    if job.get("decision") != "manual_review":
        continue

    original_job = discovered_by_url.get(job.get("url"), {})
    description = (
        original_job.get("description")
        or original_job.get("descriptionPlain")
        or job.get("description")
        or ""
    )

    print("\n" + "=" * 80)
    print("COMPANY:", job.get("company"))
    print("TITLE:", job.get("title"))
    print("LOCATION:", job.get("location"))
    print("EXPERIENCE:", job.get("experience_requirement"))
    print("URL:", job.get("url"))

    print("\nDESCRIPTION:")
    if description:
        print(description[:6000])
    else:
        print("DESCRIPTION NOT FOUND")
        print("Discovered job fields:", list(original_job.keys()))

    print("\n" + "=" * 80)
