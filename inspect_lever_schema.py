
import requests

url = "https://api.lever.co/v0/postings/meesho"

response = requests.get(
    url,
    params={"mode": "json"},
    timeout=30
)
response.raise_for_status()

jobs = response.json()

print("Total jobs:", len(jobs))

for index, job in enumerate(jobs[:3], start=1):
    print("\n" + "=" * 60)
    print("JOB", index)
    print("=" * 60)

    print("\nAvailable keys:")
    print(list(job.keys()))

    print("\nTitle:")
    print(job.get("text"))

    print("\nDescriptionPlain:")
    print(repr(job.get("descriptionPlain"))[:500])

    print("\nDescription HTML:")
    print(repr(job.get("description"))[:500])

    print("\nLists:")
    print(repr(job.get("lists"))[:1000])

    print("\nAdditional:")
    print(repr(job.get("additional"))[:500])

    print("\nAdditionalPlain:")
    print(repr(job.get("additionalPlain"))[:500])
