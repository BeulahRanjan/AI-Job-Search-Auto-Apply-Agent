
import json
from pathlib import Path

input_path = Path("data/discovered_jobs.json")
output_path = Path("data/job_review.txt")

with open(input_path, "r", encoding="utf-8") as file:
    data = json.load(file)

jobs = data.get("jobs", [])

with open(output_path, "w", encoding="utf-8") as file:

    for index, job in enumerate(jobs, start=1):

        file.write("=" * 80 + "\n")
        file.write(f"JOB {index}\n")
        file.write("=" * 80 + "\n")

        file.write(f"Company: {job.get('company')}\n")
        file.write(f"Title: {job.get('title')}\n")
        file.write(f"Location: {job.get('location')}\n")
        file.write(f"Salary: {job.get('salary')}\n")
        file.write(f"Employment type: {job.get('employment_type')}\n")
        file.write(f"Workplace type: {job.get('workplace_type')}\n")
        file.write(f"Remote: {job.get('is_remote')}\n")
        file.write(f"URL: {job.get('url')}\n")

        file.write("\nJOB DESCRIPTION:\n")
        file.write(job.get("description") or "Not available")

        file.write("\n\n\n")

print(f"Saved details of {len(jobs)} jobs to {output_path}")
