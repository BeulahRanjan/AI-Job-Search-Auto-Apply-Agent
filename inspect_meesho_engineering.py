
import requests

url = "https://api.lever.co/v0/postings/meesho"

response = requests.get(
    url,
    params={"mode": "json"},
    timeout=30
)
response.raise_for_status()

jobs = response.json()

for job in jobs:
    title = job.get("text", "")

    if "Software Development Engineer III" in title:
        print("\n" + "=" * 70)
        print("TITLE:", title)
        print("URL:", job.get("hostedUrl"))

        for field in [
            "descriptionPlain",
            "descriptionBodyPlain",
            "openingPlain"
        ]:
            value = job.get(field) or ""
            print(f"\n{field} length:", len(value))
            print(value[:1500])

        print("\nSTRUCTURED LISTS:")
        for section in job.get("lists", []):
            print("\nSECTION:", section.get("text"))
            print((section.get("content") or "")[:1500])

