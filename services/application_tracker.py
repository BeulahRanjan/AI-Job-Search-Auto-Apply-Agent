
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = PROJECT_DIR / "data" / "applications.db"
RANKED_FILE = PROJECT_DIR / "data" / "ranked_jobs.json"

VALID_STATUSES = {
    "needs_review",
    "shortlisted",
    "approved",
    "applied",
    "rejected",
    "interview",
    "offer",
}


def current_time():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class ApplicationTracker:

    def __init__(self):
        DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.initialize_database()

    def connect(self):
        return sqlite3.connect(DATABASE_FILE)

    def initialize_database(self):
        with self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company TEXT NOT NULL,
                    title TEXT NOT NULL,
                    location TEXT,
                    url TEXT NOT NULL UNIQUE,
                    decision TEXT NOT NULL,
                    skills_match_percentage REAL,
                    review_priority TEXT,
                    salary_status TEXT,
                    experience_status TEXT,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    approved_at TEXT,
                    applied_at TEXT,
                    notes TEXT DEFAULT ''
                )
            """)

    def sync_ranked_jobs(self):
        if not RANKED_FILE.exists():
            raise FileNotFoundError(
                f"Ranked jobs file not found: {RANKED_FILE}"
            )

        with open(RANKED_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        jobs = data.get("jobs", [])
        added = 0
        updated = 0
        skipped = 0

        with self.connect() as connection:

            for job in jobs:

                decision = job.get("decision")

                # Never track excluded jobs.
                if decision not in ("eligible", "manual_review"):
                    skipped += 1
                    continue

                url = job.get("url")

                if not url:
                    skipped += 1
                    continue

                existing = connection.execute(
                    "SELECT id FROM applications WHERE url = ?",
                    (url,)
                ).fetchone()

                initial_status = (
                    "shortlisted"
                    if decision == "eligible"
                    else "needs_review"
                )

                values = (
                    job.get("company") or "Unknown",
                    job.get("title") or "Untitled",
                    job.get("location") or "Not specified",
                    decision,
                    job.get("skills_match_percentage"),
                    job.get("review_priority"),
                    job.get("salary_status"),
                    job.get("experience_status"),
                    current_time(),
                )

                if existing:
                    connection.execute("""
                        UPDATE applications
                        SET company = ?,
                            title = ?,
                            location = ?,
                            decision = ?,
                            skills_match_percentage = ?,
                            review_priority = ?,
                            salary_status = ?,
                            experience_status = ?,
                            updated_at = ?
                        WHERE url = ?
                    """, (*values, url))
                    updated += 1

                else:
                    now = current_time()

                    connection.execute("""
                        INSERT INTO applications (
                            company, title, location, url, decision,
                            skills_match_percentage, review_priority,
                            salary_status, experience_status, status,
                            created_at, updated_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        values[0],
                        values[1],
                        values[2],
                        url,
                        values[3],
                        values[4],
                        values[5],
                        values[6],
                        values[7],
                        initial_status,
                        now,
                        now,
                    ))
                    added += 1

        print("\n========== DATABASE SYNC ==========")
        print(f"New jobs added: {added}")
        print(f"Existing jobs updated: {updated}")
        print(f"Jobs skipped: {skipped}")
        print(f"Database: {DATABASE_FILE}")

        if added + updated == 0:
            print(
                "No eligible or manual-review jobs are currently "
                "available to track."
            )

    def list_applications(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT id, company, title, location,
                       skills_match_percentage, status, url
                FROM applications
                ORDER BY id DESC
            """).fetchall()

        print("\n========== APPLICATION TRACKER ==========")

        if not rows:
            print("No applications are currently being tracked.")
            return

        for row in rows:
            job_id, company, title, location, score, status, url = row

            print("\n" + "-" * 60)
            print(f"ID: {job_id}")
            print(f"Company: {company}")
            print(f"Title: {title}")
            print(f"Location: {location}")
            print(f"Skills match: {score}%")
            print(f"Status: {status}")
            print(f"URL: {url}")

    def update_status(self, job_id, new_status):
        if new_status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {new_status}")

        with self.connect() as connection:

            row = connection.execute(
                "SELECT status FROM applications WHERE id = ?",
                (job_id,)
            ).fetchone()

            if not row:
                print(f"No tracked job found with ID {job_id}.")
                return

            old_status = row[0]

            if new_status == "approved" and old_status not in (
                "shortlisted", "needs_review"
            ):
                print(
                    "Only shortlisted or review-pending jobs "
                    "can be approved."
                )
                return

            if new_status == "applied" and old_status != "approved":
                print(
                    "Approve the job before marking it as applied."
                )
                return

            now = current_time()

            connection.execute("""
                UPDATE applications
                SET status = ?,
                    updated_at = ?,
                    approved_at = CASE
                        WHEN ? = 'approved' THEN ?
                        ELSE approved_at
                    END,
                    applied_at = CASE
                        WHEN ? = 'applied' THEN ?
                        ELSE applied_at
                    END
                WHERE id = ?
            """, (
                new_status, now,
                new_status, now,
                new_status, now,
                job_id,
            ))

        print(
            f"Job {job_id} status updated: "
            f"{old_status} -> {new_status}"
        )


def main():
    parser = argparse.ArgumentParser(
        description="AI Job Application Tracker"
    )

    parser.add_argument(
        "command",
        choices=["sync", "list", "approve", "applied", "status"]
    )
    parser.add_argument("job_id", nargs="?", type=int)
    parser.add_argument("new_status", nargs="?")

    args = parser.parse_args()

    tracker = ApplicationTracker()

    if args.command == "sync":
        tracker.sync_ranked_jobs()

    elif args.command == "list":
        tracker.list_applications()

    elif args.command == "approve":
        if args.job_id is None:
            parser.error("approve requires a job ID")
        tracker.update_status(args.job_id, "approved")

    elif args.command == "applied":
        if args.job_id is None:
            parser.error("applied requires a job ID")
        tracker.update_status(args.job_id, "applied")

    elif args.command == "status":
        if args.job_id is None or not args.new_status:
            parser.error("status requires a job ID and a new status")
        tracker.update_status(args.job_id, args.new_status)


if __name__ == "__main__":
    main()
