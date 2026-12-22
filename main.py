
from pathlib import Path
from services.application_tracker import ApplicationTracker
from services.job_sources import JobDiscovery
from services.job_eligibility import JobEligibility
from services.skills_matcher import SkillsMatcher
from services.job_ranker import JobRanker


def run_pipeline():

    print("\n" + "=" * 60)
    print("       AI JOB SEARCH AND AUTO-APPLY AGENT")
    print("=" * 60)

    # --------------------------------------------------
    # STEP 1: JOB DISCOVERY
    # --------------------------------------------------

    print("\n[STEP 1/5] Discovering jobs...")

    discovery = JobDiscovery()

    all_jobs = discovery.discover_jobs()

    if not all_jobs:
        print("No jobs retrieved. Pipeline stopped.")
        return

    relevant_jobs = discovery.filter_jobs(all_jobs)

    discovery.save_jobs(relevant_jobs)

    if not relevant_jobs:
        print("No relevant jobs found. Pipeline stopped.")
        return

    print(f"Jobs retrieved: {len(all_jobs)}")
    print(f"Relevant jobs: {len(relevant_jobs)}")

    # --------------------------------------------------
    # STEP 2: EXPERIENCE AND SALARY ELIGIBILITY
    # --------------------------------------------------

    print("\n[STEP 2/5] Checking experience and salary eligibility...")

    eligibility = JobEligibility()
    eligibility.run()

    # --------------------------------------------------
    # STEP 3: SKILLS MATCHING
    # --------------------------------------------------

    print("\n[STEP 3/5] Matching jobs with your skills...")

    matcher = SkillsMatcher()
    matcher.run()

    # --------------------------------------------------
    # STEP 4: JOB RANKING
    # --------------------------------------------------

    print("\n[STEP 4/5] Ranking jobs...")

    ranker = JobRanker()
    ranker.run()

    print("\n[STEP 5/5] Updating application tracker...")
    tracker = ApplicationTracker()
    tracker.sync_ranked_jobs()
    tracker.list_applications()
    # --------------------------------------------------
    # COMPLETION
    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("             PIPELINE COMPLETED")
    print("=" * 60)

    output_files = [
        "data/discovered_jobs.json",
        "data/job_eligibility.json",
        "data/job_skill_matches.json",
        "data/ranked_jobs.json"
    ]

    print("\nGenerated output files:")

    for file in output_files:
        if Path(file).exists():
            print(f"[OK] {file}")
        else:
            print(f"[MISSING] {file}")

    print("\nReview data/ranked_jobs.json for your shortlisted jobs.")


if __name__ == "__main__":
    try:
        run_pipeline()

    except Exception as error:
        print("\nPIPELINE FAILED")
        print(f"Error: {error}")
        raise
