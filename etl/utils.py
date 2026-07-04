"""
PolicyPulse — ETL Utilities
Shared helpers for data pipelines: fiscal year conversion, state mapping, logging.
"""

import os
from pathlib import Path
from loguru import logger

# --- Project Paths ---
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
EXTERNAL_DIR = DATA_DIR / "external"

# Ensure directories exist
for d in [RAW_DIR, PROCESSED_DIR, EXTERNAL_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# --- Fiscal Year Helpers ---
FISCAL_YEARS = [
    "2014-15", "2015-16", "2016-17", "2017-18", "2018-19",
    "2019-20", "2020-21", "2021-22", "2022-23", "2023-24",
    "2024-25", "2025-26",
]


def fy_to_start_year(fy: str) -> int:
    """Convert '2014-15' to 2014."""
    return int(fy.split("-")[0])


def fy_to_end_year(fy: str) -> int:
    """Convert '2014-15' to 2015."""
    start = fy_to_start_year(fy)
    return start + 1


def start_year_to_fy(year: int) -> str:
    """Convert 2014 to '2014-15'."""
    return f"{year}-{str(year + 1)[-2:]}"


# --- State / UT Mapping ---
STATES = {
    "AP": "Andhra Pradesh",
    "AR": "Arunachal Pradesh",
    "AS": "Assam",
    "BR": "Bihar",
    "CG": "Chhattisgarh",
    "GA": "Goa",
    "GJ": "Gujarat",
    "HR": "Haryana",
    "HP": "Himachal Pradesh",
    "JH": "Jharkhand",
    "KA": "Karnataka",
    "KL": "Kerala",
    "MP": "Madhya Pradesh",
    "MH": "Maharashtra",
    "MN": "Manipur",
    "ML": "Meghalaya",
    "MZ": "Mizoram",
    "NL": "Nagaland",
    "OD": "Odisha",
    "PB": "Punjab",
    "RJ": "Rajasthan",
    "SK": "Sikkim",
    "TN": "Tamil Nadu",
    "TS": "Telangana",
    "TR": "Tripura",
    "UP": "Uttar Pradesh",
    "UK": "Uttarakhand",
    "WB": "West Bengal",
    "AN": "Andaman & Nicobar",
    "CH": "Chandigarh",
    "DN": "Dadra & Nagar Haveli",
    "DL": "Delhi",
    "JK": "Jammu & Kashmir",
    "LA": "Ladakh",
    "LD": "Lakshadweep",
    "PY": "Puducherry",
}

STATE_REGIONS = {
    "AP": "South", "AR": "NE", "AS": "NE", "BR": "East", "CG": "Central",
    "GA": "West", "GJ": "West", "HR": "North", "HP": "North", "JH": "East",
    "KA": "South", "KL": "South", "MP": "Central", "MH": "West", "MN": "NE",
    "ML": "NE", "MZ": "NE", "NL": "NE", "OD": "East", "PB": "North",
    "RJ": "North", "SK": "NE", "TN": "South", "TS": "South", "TR": "NE",
    "UP": "North", "UK": "North", "WB": "East", "AN": "South", "CH": "North",
    "DN": "West", "DL": "North", "JK": "North", "LA": "North",
    "LD": "South", "PY": "South",
}

UTS = {"AN", "CH", "DN", "DL", "JK", "LA", "LD", "PY"}

# Major MGNREGA states (high employment generation)
MAJOR_STATES = [
    "RJ", "WB", "UP", "TN", "MP", "AP", "TS", "BR",
    "CG", "JH", "OD", "MH", "KA", "KL", "GJ", "HR",
    "HP", "UK", "AS", "TR",
]

# Districts per state (representative sample for synthetic data)
DISTRICTS_PER_STATE = {
    "AP": ["Anantapur", "Chittoor", "Guntur", "Kurnool", "Prakasam", "Srikakulam",
            "Visakhapatnam", "Vizianagaram", "East Godavari", "West Godavari",
            "Krishna", "Nellore", "YSR Kadapa"],
    "AR": ["East Kameng", "Papum Pare", "Lower Subansiri", "Changlang", "Tawang"],
    "AS": ["Kamrup", "Nagaon", "Sonitpur", "Dibrugarh", "Jorhat", "Cachar",
            "Goalpara", "Darrang", "Barpeta", "Dhubri"],
    "BR": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur", "Purnia", "Darbhanga",
            "Madhubani", "Vaishali", "Nalanda", "Samastipur", "Begusarai",
            "East Champaran", "West Champaran", "Sitamarhi", "Araria"],
    "CG": ["Raipur", "Bilaspur", "Durg", "Rajnandgaon", "Korba", "Surguja",
            "Bastar", "Jashpur", "Kanker", "Mahasamund"],
    "GA": ["North Goa", "South Goa"],
    "GJ": ["Ahmedabad", "Banaskantha", "Dahod", "Panchmahal", "Sabarkantha",
            "Narmada", "Tapi", "Dang", "Kutch", "Surendranagar"],
    "HR": ["Mahendragarh", "Mewat", "Palwal", "Sirsa", "Jhajjar",
            "Rewari", "Hisar", "Bhiwani", "Fatehabad", "Jind"],
    "HP": ["Shimla", "Kangra", "Mandi", "Kullu", "Chamba",
            "Sirmour", "Bilaspur", "Hamirpur", "Solan", "Una"],
    "JH": ["Ranchi", "Gumla", "West Singhbhum", "Dumka", "Palamu",
            "Godda", "Sahebganj", "Latehar", "Khunti", "Simdega"],
    "KA": ["Raichur", "Yadgir", "Gulbarga", "Bidar", "Koppal",
            "Bellary", "Chitradurga", "Davangere", "Haveri", "Tumkur"],
    "KL": ["Wayanad", "Palakkad", "Idukki", "Malappuram", "Kasaragod",
            "Kannur", "Kozhikode", "Thrissur", "Ernakulam", "Alappuzha"],
    "MP": ["Sheopur", "Tikamgarh", "Chhatarpur", "Panna", "Damoh",
            "Satna", "Rewa", "Sidhi", "Mandla", "Dindori",
            "Betul", "Chhindwara", "Seoni", "Balaghat", "Barwani"],
    "MH": ["Nandurbar", "Dhule", "Jalgaon", "Washim", "Hingoli",
            "Gadchiroli", "Gondiya", "Bhandara", "Yavatmal", "Chandrapur",
            "Wardha", "Amravati", "Osmanabad", "Latur", "Parbhani"],
    "MN": ["Imphal East", "Imphal West", "Churachandpur", "Thoubal", "Bishnupur"],
    "ML": ["East Khasi Hills", "West Garo Hills", "Ri-Bhoi", "Jaintia Hills", "West Khasi Hills"],
    "MZ": ["Aizawl", "Lunglei", "Champhai", "Serchhip", "Kolasib"],
    "NL": ["Kohima", "Dimapur", "Mokokchung", "Mon", "Zunheboto"],
    "OD": ["Kalahandi", "Nuapada", "Bolangir", "Koraput", "Malkangiri",
            "Rayagada", "Nabarangpur", "Gajapati", "Kendujhar", "Mayurbhanj",
            "Ganjam", "Bargarh", "Sundergarh", "Jharsuguda", "Sambalpur"],
    "PB": ["Mansa", "Bathinda", "Muktsar", "Sangrur", "Fazilka",
            "Firozpur", "Moga", "Faridkot", "Barnala", "Hoshiarpur"],
    "RJ": ["Barmer", "Jaisalmer", "Jodhpur", "Jalore", "Sirohi",
            "Udaipur", "Dungarpur", "Banswara", "Pratapgarh", "Rajsamand",
            "Bhilwara", "Tonk", "Bundi", "Chittorgarh", "Nagaur",
            "Pali", "Ajmer", "Jhunjhunu", "Alwar", "Bharatpur"],
    "SK": ["East Sikkim", "West Sikkim", "North Sikkim", "South Sikkim"],
    "TN": ["Villupuram", "Cuddalore", "Tiruvannamalai", "Dindigul",
            "Sivaganga", "Ramanathapuram", "Virudhunagar", "Theni",
            "Perambalur", "Ariyalur", "Nagapattinam", "Thiruvarur",
            "Thanjavur", "Pudukkottai", "Karur"],
    "TS": ["Adilabad", "Karimnagar", "Warangal", "Khammam", "Nalgonda",
            "Mahbubnagar", "Medak", "Nizamabad", "Rangareddy", "Sangareddy"],
    "TR": ["West Tripura", "South Tripura", "Dhalai", "North Tripura", "Gomati"],
    "UP": ["Sonbhadra", "Mirzapur", "Chandauli", "Chitrakoot", "Banda",
            "Hamirpur", "Mahoba", "Lalitpur", "Jhansi", "Bahraich",
            "Shravasti", "Balrampur", "Siddharthnagar", "Gorakhpur",
            "Azamgarh", "Jaunpur", "Pratapgarh", "Sultanpur",
            "Fatehpur", "Hardoi"],
    "UK": ["Tehri Garhwal", "Pauri Garhwal", "Chamoli", "Rudraprayag",
            "Uttarkashi", "Champawat", "Pithoragarh", "Bageshwar",
            "Almora", "Nainital"],
    "WB": ["Purulia", "Bankura", "Birbhum", "Murshidabad", "Malda",
            "South 24 Parganas", "North 24 Parganas", "Jalpaiguri",
            "Cooch Behar", "Uttar Dinajpur", "Dakshin Dinajpur",
            "Nadia", "Hooghly", "West Midnapore", "East Midnapore"],
}


def get_all_districts() -> list[tuple[str, str]]:
    """Returns list of (state_code, district_name) tuples for all districts."""
    districts = []
    for state_code, district_list in DISTRICTS_PER_STATE.items():
        for district_name in district_list:
            districts.append((state_code, district_name))
    return districts


# --- Logging Setup ---
def setup_logger(name: str = "policypulse"):
    """Configure loguru logger for ETL pipelines."""
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    logger.add(
        log_dir / f"{name}.log",
        rotation="10 MB",
        retention="7 days",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
    return logger
