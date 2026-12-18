from services.job_sources import JobDiscovery


def main():
    agent = JobDiscovery()

    print("\n========== JOB DISCOVERY ==========\n")

    jobs = agent.discover_jobs()

    print("\nTotal jobs retrieved:", len(jobs))

    filtered_jobs = agent.filter_jobs(jobs)

    print("\n========== FILTERING ==========\n")
    print("Relevant jobs:", len(filtered_jobs))

    agent.save_jobs(filtered_jobs)

    print("\nSaved jobs to data/discovered_jobs.json")

    print("\n========== MATCHING JOBS ==========\n")

    for index, job in enumerate(filtered_jobs, start=1):
        print(f"\nJob {index}")
        print("Company:", job["company"])
        print("Title:", job["title"])
        print("Location:", job["location"])
        print("Application URL:", job["url"])


if __name__ == "__main__":
    main()