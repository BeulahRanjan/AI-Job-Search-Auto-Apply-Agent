import html
import re
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

from config import (
    GREENHOUSE_BOARDS,
    LEVER_SITES,
    ASHBY_BOARDS,
    JOB_TITLES,
    PREFERRED_LOCATIONS
)


def clean_html(raw_html):
    """Convert HTML job-description content into readable plain text."""

    if not raw_html:
        return ""

    text = re.sub(
        r"(?i)<br\s*/?>",
        "\n",
        raw_html
    )

    text = re.sub(
        r"(?i)</(?:p|div|li|h[1-6]|ul|ol)>",
        "\n",
        text
    )

    text = re.sub(r"<[^>]+>", " ", text)

    text = html.unescape(text)

    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
    ]

    return "\n".join(
        line for line in lines if line
    )

class JobDiscovery:

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "JobSearchAgent/1.0"
        })

    # ==========================================
    # GREENHOUSE
    # ==========================================

    def fetch_greenhouse_jobs(self, board):

        url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs"

        response = self.session.get(
            url,
            params={"content": "true"},
            timeout=20
        )
        response.raise_for_status()

        jobs = response.json().get("jobs", [])
        results = []

        for job in jobs:
            results.append({
                "source": "Greenhouse",
                "source_id": str(job.get("id", "")),
                "company": board,
                "title": job.get("title", ""),
                "location": job.get("location", {}).get("name", ""),
                "description": job.get("content", ""),
                "url": job.get("absolute_url", ""),
                "salary": None,
                "posted_at": None
            })

        return results

    # ==========================================
    # LEVER
    # ==========================================

    def fetch_lever_jobs(self, site):

        url = f"https://api.lever.co/v0/postings/{site}"

        response = self.session.get(
            url,
            params={"mode": "json"},
            timeout=20
        )

        response.raise_for_status()

        jobs = response.json()
        results = []

        for job in jobs:

            categories = job.get("categories", {})

            description_parts = []
            seen_parts = set()

            # Collect available plain-text description fields.
            description_fields = [
                job.get("descriptionPlain", ""),
                job.get("descriptionBodyPlain", ""),
                job.get("openingPlain", "")
            ]

            for part in description_fields:

                cleaned = clean_html(part)

                if cleaned and cleaned not in seen_parts:
                    description_parts.append(cleaned)
                    seen_parts.add(cleaned)

            # Include structured sections:
            # responsibilities, qualifications, requirements, etc.
            for section in job.get("lists", []):

                section_title = clean_html(
                    section.get("text", "")
                )

                section_content = clean_html(
                    section.get("content", "")
                )

                if section_content:

                    section_text = (
                        f"\n{section_title}\n"
                        f"{section_content}"
                    )

                    if section_text not in seen_parts:
                        description_parts.append(section_text)
                        seen_parts.add(section_text)

            # Fallback to HTML description if plain text is unavailable.
            if not description_parts:

                fallback = clean_html(
                    job.get("description", "")
                )

                if fallback:
                    description_parts.append(fallback)

            full_description = "\n\n".join(
                description_parts
            )

            results.append({
                "source": "Lever",
                "source_id": str(job.get("id", "")),
                "company": site,
                "title": job.get("text", ""),
                "location": categories.get("location", ""),
                "workplace_type": job.get("workplaceType", ""),
                "description": full_description,
                "url": job.get("hostedUrl", ""),
                "apply_url": job.get("applyUrl", ""),
                "salary": job.get("salaryRange"),
                "posted_at": job.get("createdAt")
            })

        return results


    # ==========================================
    # ASHBY
    # ==========================================

    def fetch_ashby_jobs(self, board):

        url = f"https://api.ashbyhq.com/posting-api/job-board/{board}"

        response = self.session.get(
            url,
            params={"includeCompensation": "true"},
            timeout=30
        )
        response.raise_for_status()

        jobs = response.json().get("jobs", [])
        results = []

        for job in jobs:

            location = job.get("location", "") or ""

            workplace_type = job.get("workplaceType", "") or ""

            # Preserve both fields for accurate location filtering.
            results.append({
                "source": "Ashby",
                "source_id": str(job.get("id", "")),
                "company": board,
                "title": job.get("title", ""),
                "location": location,
                "workplace_type": workplace_type,
                "description": (
                    job.get("descriptionPlain", "")
                    or job.get("descriptionHtml", "")
                    or ""
                ),
                "url": job.get("jobUrl", ""),
                "salary": job.get("compensation"),
                "posted_at": job.get("publishedAt")
            })

        return results

    # ==========================================
    # DISCOVER FROM ALL SOURCES
    # ==========================================

    def discover_jobs(self):

        all_jobs = []

        print("\n========== JOB DISCOVERY ==========\n")

        for board in GREENHOUSE_BOARDS:
            try:
                jobs = self.fetch_greenhouse_jobs(board)
                all_jobs.extend(jobs)

                print(
                    f"[Greenhouse] {board}: "
                    f"{len(jobs)} jobs found"
                )

            except requests.RequestException as error:
                print(f"[Greenhouse] {board} failed: {error}")

        for site in LEVER_SITES:
            try:
                jobs = self.fetch_lever_jobs(site)
                all_jobs.extend(jobs)

                print(
                    f"[Lever] {site}: "
                    f"{len(jobs)} jobs found"
                )

            except requests.RequestException as error:
                print(f"[Lever] {site} failed: {error}")

        for board in ASHBY_BOARDS:
            try:
                jobs = self.fetch_ashby_jobs(board)
                all_jobs.extend(jobs)

                print(
                    f"[Ashby] {board}: "
                    f"{len(jobs)} jobs found"
                )

            except requests.RequestException as error:
                print(f"[Ashby] {board} failed: {error}")

        unique_jobs = self.remove_duplicates(all_jobs)

        print(
            f"\nTotal unique jobs retrieved: "
            f"{len(unique_jobs)}"
        )

        return unique_jobs

    # ==========================================
    # REMOVE DUPLICATES
    # ==========================================

    def remove_duplicates(self, jobs):

        unique_jobs = {}

        for job in jobs:

            url = (job.get("url") or "").strip()

            if not url:
                url = (
                    f"{job.get('source')}-"
                    f"{job.get('company')}-"
                    f"{job.get('source_id')}"
                )

            if url not in unique_jobs:
                unique_jobs[url] = job

        return list(unique_jobs.values())

    # ==========================================
    # CHECK RELEVANT JOB TITLES
    # ==========================================

    
    def is_relevant_title(self, title):

        title = str(title or "").lower().strip()

        # Normalize punctuation and whitespace.
        normalized_title = re.sub(
            r"[^a-z0-9+#.]+",
            " ",
            title
        )

        normalized_title = re.sub(
            r"\s+",
            " ",
            normalized_title
        ).strip()

        # Use configured titles as the source of truth.
        configured_titles = [
            re.sub(
                r"\s+",
                " ",
                re.sub(r"[^a-z0-9+#.]+", " ", item.lower())
            ).strip()
            for item in JOB_TITLES
        ]

        # Match complete title phrases, not arbitrary substrings.
        if any(
            re.search(
                rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])",
                normalized_title
            )
            for keyword in configured_titles
        ):
            return True

        # Additional related software development titles.
        additional_titles = [
            "full stack developer",
            "full stack engineer",
            "web developer",
            "web engineer",
            "frontend developer",
            "frontend engineer",
            "front end developer",
            "front end engineer",
            "associate developer",
            "graduate developer",
            "graduate software developer",
            "enterprise applications developer",
            "engineering intern",
            "development intern",
            "entry level developer",
            "trainee developer",
            "sde",
            "sde 1",
            "sde 2"
        ]

        return any(
            re.search(
                rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])",
                normalized_title
            )
            for keyword in additional_titles
        )


    # ==========================================
    # CHECK PREFERRED LOCATIONS
    # ==========================================

   
    def is_preferred_location(self, job):

        location = str(job.get("location") or "").lower().strip()

        workplace_type = str(
            job.get("workplace_type") or ""
        ).lower().strip()

        combined = f"{location} {workplace_type}"

        # Preferred Indian cities
        preferred_cities = [
            "bhubaneswar",
            "pune",
            "bengaluru",
            "bangalore",
            "hyderabad"
        ]

        # Check Indian city matches
        for city in preferred_cities:
            if city in combined:
                return True

        # Accept remote roles only if India is explicitly mentioned
        if "remote" in combined and "india" in combined:
            return True

        return False


    # ==========================================
    # FILTER RELEVANT JOBS
    # ==========================================

    def filter_jobs(self, jobs):

        filtered_jobs = []

        rejected_title = 0
        rejected_location = 0

        for job in jobs:

            title_match = self.is_relevant_title(
                job.get("title", "")
            )

            location_match = self.is_preferred_location(job)

            if not title_match:
                rejected_title += 1
                continue

            if not location_match:
                rejected_location += 1
                continue

            filtered_jobs.append(job)

        print("\n========== FILTER SUMMARY ==========")
        print(f"Jobs received: {len(jobs)}")
        print(f"Rejected by title: {rejected_title}")
        print(f"Rejected by location: {rejected_location}")
        print(f"Relevant jobs retained: {len(filtered_jobs)}")

        return filtered_jobs

    # ==========================================
    # SAVE JOBS
    # ==========================================

    def save_jobs(self, jobs):

        Path("data").mkdir(exist_ok=True)

        output = {
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "total_jobs": len(jobs),
            "jobs": jobs
        }

        with open(
            "data/discovered_jobs.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                output,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nSaved {len(jobs)} jobs "
            "to data/discovered_jobs.json"
        )
