"""
RailRiskAI — Central Shared Configuration
Single Source of Truth for all routes, disruption categories, risk classes, and model parameters.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
MODELS_DIR = os.path.join(BASE_DIR, "models")
EXCEL_DIR = os.path.join(BASE_DIR, "excel")
POWERBI_DIR = os.path.join(BASE_DIR, "powerbi")

# Create required output directories
for folder in [DATA_DIR, MODELS_DIR, EXCEL_DIR, POWERBI_DIR]:
    os.makedirs(folder, exist_ok=True)

# 4 Risk Categories Definition
RISK_CATEGORIES = {
    0: {
        "id": "on_time",
        "label": "On Time",
        "delay_range": "0 – 15 mins",
        "color": "#10b981",  # Signal Green
        "bg_glow": "rgba(16, 185, 129, 0.15)",
        "badge_class": "badge-on-time",
        "advisory": "Minimal disruption expected. Standard journey timeline anticipated."
    },
    1: {
        "id": "minor_delay",
        "label": "Minor Delay",
        "delay_range": "16 – 60 mins",
        "color": "#f59e0b",  # Amber / Yellow
        "bg_glow": "rgba(245, 158, 11, 0.15)",
        "badge_class": "badge-minor-delay",
        "advisory": "Slight scheduling buffer recommended. Moderate congestion at major junctions."
    },
    2: {
        "id": "major_delay",
        "label": "Major Delay",
        "delay_range": "61 – 180 mins",
        "color": "#f97316",  # Warm Orange
        "bg_glow": "rgba(249, 115, 22, 0.15)",
        "badge_class": "badge-major-delay",
        "advisory": "High disruption risk. Severe weather or track single-line bottleneck active."
    },
    3: {
        "id": "likely_cancelled",
        "label": "Likely Cancelled",
        "delay_range": "> 180 mins / Cancelled",
        "color": "#ef4444",  # Crimson Red
        "bg_glow": "rgba(239, 68, 68, 0.15)",
        "badge_class": "badge-cancelled",
        "advisory": "Critical disruption alert. High probability of service cancellation or massive delay (>3 hrs). Alternative travel planning strongly advised."
    }
}

# Disruption Category Definitions
DISRUPTION_CATEGORIES = {
    "fog": {
        "title": "Fog-Prone Routes",
        "subtitle": "North India Dec–Jan dense fog visibility disruption risk",
        "icon": "cloud-fog"
    },
    "monsoon": {
        "title": "Monsoon-Prone Routes",
        "subtitle": "Western Ghats landslides & Assam flood zone vulnerability",
        "icon": "cloud-rain"
    },
    "festival": {
        "title": "Festival-Surge Prone Routes",
        "subtitle": "Diwali, Chhath Puja & Holi overcrowding & bottleneck risk",
        "icon": "users"
    },
    "congestion": {
        "title": "High-Congestion Junction Routes",
        "subtitle": "Heavy freight & passenger trunk line bottleneck corridors",
        "icon": "git-merge"
    }
}

# 11 Indian Train Routes — Single Source of Truth
ROUTES = [
    # --- Fog-Prone (North India, Dec-Jan) ---
    {
        "train_number": "12013",
        "train_name": "Amritsar Shatabdi Express",
        "origin_dest": "New Delhi (NDLS) ➔ Amritsar (ASR)",
        "category_id": "fog",
        "category_name": "Fog-Prone",
        "track_type": "Double",
        "junction_count": 8,
        "historical_ontime_pct": 64.2,
        "default_risk_level": 2,  # Major Delay during fog
        "risk_description": "Crosses the dense Northern Plains fog belt (Ambala-Ludhiana section). Extreme Dec-Jan morning departure delay risk.",
        "icon": "cloud-fog"
    },
    {
        "train_number": "12004",
        "train_name": "Lucknow Swarna Shatabdi",
        "origin_dest": "New Delhi (NDLS) ➔ Lucknow (LKO)",
        "category_id": "fog",
        "category_name": "Fog-Prone",
        "track_type": "Double",
        "junction_count": 6,
        "historical_ontime_pct": 71.8,
        "default_risk_level": 1,
        "risk_description": "Passes Ghaziabad–Kanpur high-density corridor. Prone to severe speed restrictions during winter zero-visibility windows.",
        "icon": "cloud-fog"
    },
    {
        "train_number": "12302",
        "train_name": "Howrah Rajdhani Express",
        "origin_dest": "New Delhi (NDLS) ➔ Howrah (HWH)",
        "category_id": "fog",
        "category_name": "Fog-Prone",
        "track_type": "Double",
        "junction_count": 12,
        "historical_ontime_pct": 78.4,
        "default_risk_level": 1,
        "risk_description": "Northern leg heavily impacted by winter fog, compounding downstream congestion through Prayagraj and Pandit Deen Dayal Upadhyaya junctions.",
        "icon": "cloud-fog"
    },

    # --- Monsoon-Prone (Western Ghats / NE Floods) ---
    {
        "train_number": "10111",
        "train_name": "Konkan Kanya Express",
        "origin_dest": "Mumbai CSMT ➔ Madgaon (MAO)",
        "category_id": "monsoon",
        "category_name": "Monsoon-Prone",
        "track_type": "Single",
        "junction_count": 9,
        "historical_ontime_pct": 58.6,
        "default_risk_level": 2,
        "risk_description": "Navigates 91 tunnels and 2,000+ bridges along Konkan Railway single track. High landslide & boulder-fall risk Jun–Sep.",
        "icon": "cloud-rain"
    },
    {
        "train_number": "12123",
        "train_name": "Deccan Queen",
        "origin_dest": "Mumbai CSMT ➔ Pune (PUNE)",
        "category_id": "monsoon",
        "category_name": "Monsoon-Prone",
        "track_type": "Double",
        "junction_count": 5,
        "historical_ontime_pct": 82.1,
        "default_risk_level": 1,
        "risk_description": "Traverses Bhor Ghat incline. Vulnerable to torrential monsoon rain waterlogging at Karjat and Khandala ghat sections.",
        "icon": "cloud-rain"
    },
    {
        "train_number": "12086",
        "train_name": "Guwahati – Dibrugarh Shatabdi",
        "origin_dest": "Guwahati (GHY) ➔ Dibrugarh (DBRG)",
        "category_id": "monsoon",
        "category_name": "Monsoon-Prone",
        "track_type": "Single",
        "junction_count": 7,
        "historical_ontime_pct": 61.5,
        "default_risk_level": 2,
        "risk_description": "Brahmaputra basin floodplain corridor. Annual monsoon track submergence & embankment erosion threat.",
        "icon": "cloud-rain"
    },

    # --- Festival-Surge Prone (Diwali/Chhath/Holi) ---
    {
        "train_number": "12394",
        "train_name": "Sampoorna Kranti Express",
        "origin_dest": "New Delhi (NDLS) ➔ Patna (PNBE)",
        "category_id": "festival",
        "category_name": "Festival-Surge",
        "track_type": "Double",
        "junction_count": 10,
        "historical_ontime_pct": 52.3,
        "default_risk_level": 3,
        "risk_description": "Primary Chhath Puja & Diwali passenger corridor. Extreme station dwell time delays due to massive festive passenger surges.",
        "icon": "users"
    },
    {
        "train_number": "22177",
        "train_name": "Mahanagari Express",
        "origin_dest": "Mumbai CSMT ➔ Varanasi (BSB)",
        "category_id": "festival",
        "category_name": "Festival-Surge",
        "track_type": "Double",
        "junction_count": 11,
        "historical_ontime_pct": 59.8,
        "default_risk_level": 2,
        "risk_description": "Key migrant festive movement route connecting Western India to Eastern UP/Bihar. Massive seasonal crowding & scheduling pressure.",
        "icon": "users"
    },

    # --- High-Congestion Junction Routes ---
    {
        "train_number": "12007",
        "train_name": "Chennai – Mysuru Shatabdi",
        "origin_dest": "Chennai Central (MAS) ➔ Bengaluru (SBC)",
        "category_id": "congestion",
        "category_name": "High-Congestion",
        "track_type": "Double",
        "junction_count": 6,
        "historical_ontime_pct": 89.4,
        "default_risk_level": 0,
        "risk_description": "High-speed electrified double-track trunk route. Minor junction queuing near Jolarpettai during peak hours.",
        "icon": "git-merge"
    },
    {
        "train_number": "12273",
        "train_name": "Howrah – New Delhi Duronto",
        "origin_dest": "Howrah (HWH) ➔ New Delhi (NDLS)",
        "category_id": "congestion",
        "category_name": "High-Congestion",
        "track_type": "Double",
        "junction_count": 14,
        "historical_ontime_pct": 74.0,
        "default_risk_level": 1,
        "risk_description": "Grand Chord high-density freight & express corridor. Intermittent freight priority conflict around Dhanbad-Gaya trunk line.",
        "icon": "git-merge"
    },
    {
        "train_number": "12009",
        "train_name": "Mumbai Central – Ahmedabad Shatabdi",
        "origin_dest": "Mumbai Central (MMCT) ➔ Ahmedabad (ADI)",
        "category_id": "congestion",
        "category_name": "High-Congestion",
        "track_type": "Double",
        "junction_count": 7,
        "historical_ontime_pct": 91.2,
        "default_risk_level": 0,
        "risk_description": "High-priority Western Railway mainline with automatic block signaling. Highly reliable performance with localized Vadodara junction delays.",
        "icon": "git-merge"
    }
]

# Quick lookup dicts
ROUTE_BY_NUMBER = {r["train_number"]: r for r in ROUTES}

# Feature names used for training and prediction
FEATURE_NAMES = [
    "historical_ontime_pct",
    "track_type_single",
    "junction_count",
    "is_fog_season",
    "is_monsoon_season",
    "is_festival_window",
    "nlp_disruption_sentiment",
    "month",
    "day_of_week"
]

# Cost Matrix for Cost-Sensitive Evaluation
# Rows = True Class, Cols = Predicted Class [0: On Time, 1: Minor, 2: Major, 3: Cancelled]
# Heavy penalty (10.0) when true is Cancelled (3) but predicted as On Time (0)
COST_MATRIX = [
    [0.0, 1.0, 3.0, 5.0],   # True: On Time
    [1.5, 0.0, 1.0, 3.0],   # True: Minor Delay
    [4.0, 1.5, 0.0, 1.5],   # True: Major Delay
    [10.0, 6.0, 2.0, 0.0]   # True: Likely Cancelled (Stranded Passengers High Cost)
]
