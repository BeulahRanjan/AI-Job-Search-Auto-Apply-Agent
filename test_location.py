
from config import PREFERRED_LOCATIONS
from services.job_sources import JobDiscovery

discovery = JobDiscovery()

print("Configured locations:", PREFERRED_LOCATIONS)

test_locations = [
    "Bengaluru",
    "Bengaluru, India",
    "Bengaluru-VTP, India",
    "Bangalore, Karnataka",
    "Hybrid - Bangalore, India",
    "Pune, India",
    "Hyderabad, India",
    "Bhubaneswar, India",
    "Remote India",
    "Remote US | Remote India",
    "Remote US"
]

print("\n========== LOCATION TESTS ==========\n")

for location in test_locations:

    job = {
        "location": location,
        "workplace_type": ""
    }

    result = discovery.is_preferred_location(job)

    print(f"{location:35} -> {result}")
