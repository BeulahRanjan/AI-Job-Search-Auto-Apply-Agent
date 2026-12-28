
# ==========================================
# INDIA JOB SEARCH
# ==========================================

INDIA_JOB_PREFERENCES = {
    "locations": [
        "Bhubaneswar",
        "Pune",
        "Bengaluru",
        "Bangalore",
        "Hyderabad",
        "Remote"
    ],

    "minimum_monthly_salary": 15000,

    "experience_levels": [
        "Fresher",
        "Entry Level",
        "Junior",
        "0-2 years"
    ]
}


# ==========================================
# GERMANY JOB SEARCH
# ==========================================

GERMANY_JOB_PREFERENCES = {
    "locations": [
        "Germany",
        "Berlin",
        "Munich",
        "Hamburg",
        "Frankfurt",
        "Stuttgart",
        "Cologne",
        "Dusseldorf"
    ],

    "experience_levels": [
        "Graduate",
        "Entry Level",
        "Junior",
        "0-2 years"
    ],

    "minimum_monthly_salary": None,

    "country": "Germany"
}


# ==========================================
# COMMON JOB TITLES
# ==========================================

JOB_TITLES = [
    "Software Developer",
    "Software Engineer",
    "Software Development Engineer",
    "Application Developer",
    "Application Engineer",

    "Backend Developer",
    "Backend Engineer",
    "Back-end Developer",
    "Back-end Engineer",

    "Java Developer",
    ".NET Developer",
    "Dotnet Developer",
    "Node.js Developer",
    "NodeJS Developer",

    "Junior Developer",
    "Junior Software Engineer",
    "Associate Software Engineer",
    "Graduate Engineer Trainee",
    "Graduate Software Engineer",
    "Trainee Software Engineer",
    "Entry Level Software Engineer",

    "Software Engineer Intern",
    "Software Developer Intern",
    "Backend Developer Intern",
    "Backend Intern",
    "SDE Intern"
]


# ==========================================
# LEGACY SETTINGS
# Keep these for existing modules
# ==========================================

PREFERRED_LOCATIONS = INDIA_JOB_PREFERENCES["locations"]

MINIMUM_MONTHLY_SALARY = (
    INDIA_JOB_PREFERENCES["minimum_monthly_salary"]
)

EXPERIENCE_LEVELS = INDIA_JOB_PREFERENCES["experience_levels"]


# ==========================================
# EXISTING COMPANY ATS SOURCES
# ==========================================

GREENHOUSE_BOARDS = [
    "groww",
    "slice",
    "cloudsek",
    "commerceiq",
    "gitlab",
    "databricks",
]

LEVER_SITES = [
    "meesho",
    "cred",
    "100ms",
]

ASHBY_BOARDS = [
    "sarvam",
    "parspec",
    "outmarket",
    "granica",
    "notion",
    "openai",
    "atlan",
    "clickhouse",
]
