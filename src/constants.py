from pathlib import Path

YEAR = 2026
COUNTRY = "France"

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RESULTS_FILE = DATA_DIR / "survey_results_public.csv"
SCHEMA_FILE = DATA_DIR / "survey_results_schema.csv"

BASE_URL = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2026"
RESULTS_URL = f"{BASE_URL}/survey_results_public.csv"
SCHEMA_URL = f"{BASE_URL}/survey_results_schema.csv"

ACTIVE_STATUSES = [
    "Employed",
    "Independent contractor, freelancer, or self-employed",
]

COMPENSATION_MIN_USD = 10_000
COMPENSATION_MAX_USD = 400_000

MIN_SAMPLE_SIZE = 30

SAMPLE_WARNING = (
    "Volunteer respondents to an online survey: these results do not represent "
    "all developers."
)

AGE_GROUP_ORDER = [
    "Under 18 years old",
    "18-24 years old",
    "25-34 years old",
    "35-44 years old",
    "45-54 years old",
    "55-64 years old",
    "65 years or older",
]

COMPANY_SIZE_ORDER = [
    "Just me - I am a freelancer, sole proprietor, etc.",
    "Less than 20 employees",
    "20 to 99 employees",
    "100 to 499 employees",
    "500 to 999 employees",
    "1,000 to 4,999 employees",
    "5,000 to 9,999 employees",
    "10,000 or more employees",
]

WORK_SETTING_LABELS = {
    "Remote": "Fully remote",
    "In-person": "In person",
    "Hybrid (some remote, leans heavy to in-person)": "Hybrid, mostly in person",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybrid, mostly flexible",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Free choice",
}
