"""
RailRiskAI — Synthetic Data Generation Pipeline
Generates ~3,500 realistic journey records across 11 major Indian train routes spanning 24 months.
Applies domain-specific physics and disruption probabilities for Fog, Monsoon, Festival, and Congestion.
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from config import ROUTES, DATA_DIR

def generate_synthetic_data(num_records=3500, random_seed=42):
    np.random.seed(random_seed)
    random.seed(random_seed)

    start_date = datetime(2025, 1, 1)
    end_date = datetime(2026, 12, 31)
    total_days = (end_date - start_date).days

    records = []

    for i in range(num_records):
        # Pick a random route from single source of truth
        route = random.choice(ROUTES)
        train_num = route["train_number"]

        # Random date within 24 months
        random_days = random.randint(0, total_days)
        j_date = start_date + timedelta(days=random_days)
        month = j_date.month
        day_of_week = j_date.weekday()

        # Route features
        is_single_track = 1 if route["track_type"] == "Single" else 0
        junctions = route["junction_count"]
        hist_ontime = route["historical_ontime_pct"]
        cat_id = route["category_id"]

        # Seasonal Flags
        # Fog season: Dec (12) and Jan (1)
        is_fog = 1 if (month in [12, 1] and cat_id == "fog") or (month in [12, 1] and random.random() < 0.3) else 0

        # Monsoon season: Jun to Sep (6, 7, 8, 9)
        is_monsoon = 1 if (month in [6, 7, 8, 9] and cat_id == "monsoon") or (month in [7, 8] and random.random() < 0.2) else 0

        # Festival window: Oct/Nov (Diwali/Chhath) and March (Holi)
        is_festival = 1 if (month in [10, 11, 3] and cat_id == "festival") or (month in [10, 11] and random.random() < 0.25) else 0

        # Base noise & risk modifier calculation
        base_delay_lambda = (100 - hist_ontime) * 0.4

        # Risk multipliers
        multiplier = 1.0
        if is_fog:
            multiplier += random.uniform(1.5, 3.2)
        if is_monsoon:
            multiplier += random.uniform(1.2, 2.8) if is_single_track else random.uniform(0.8, 1.8)
        if is_festival:
            multiplier += random.uniform(1.8, 3.5)
        if is_single_track:
            multiplier += 0.4
        if junctions > 8:
            multiplier += 0.3

        # NLP Disruption Sentiment score (0.0 to 1.0): high chatter correlates with severe delay/cancellation
        nlp_chatter = np.clip(
            (multiplier - 1.0) * 0.25 + np.random.normal(0.2, 0.15),
            0.0, 1.0
        )
        if is_fog or is_festival:
            nlp_chatter = np.clip(nlp_chatter + random.uniform(0.1, 0.3), 0.0, 1.0)

        # Generate realistic delay in minutes
        # Weibull / Exponential tail for high disruption events
        raw_delay = np.random.exponential(scale=base_delay_lambda * multiplier)

        # Occasional severe cancellation trigger (e.g., severe fog/flooding/derailment/surge)
        is_cancelled = False
        cancellation_prob = 0.02
        if is_fog and cat_id == "fog":
            cancellation_prob += 0.08
        if is_monsoon and cat_id == "monsoon" and is_single_track:
            cancellation_prob += 0.10
        if is_festival and cat_id == "festival":
            cancellation_prob += 0.06

        if random.random() < cancellation_prob:
            is_cancelled = True
            delay_mins = random.randint(240, 600)  # > 180 mins
        else:
            delay_mins = int(round(raw_delay))

        # Assign 4-class target label
        if is_cancelled or delay_mins > 180:
            target_class = 3  # Likely Cancelled
        elif delay_mins > 60:
            target_class = 2  # Major Delay
        elif delay_mins > 15:
            target_class = 1  # Minor Delay
        else:
            target_class = 0  # On Time

        # Scheduled vs Actual departure times
        sched_dep_hour = random.choice([5, 6, 7, 8, 14, 15, 16, 20, 21])
        sched_dep_min = random.choice([0, 15, 30, 45])
        sched_dep_dt = j_date.replace(hour=sched_dep_hour, minute=sched_dep_min)

        actual_dep_dt = sched_dep_dt + timedelta(minutes=int(delay_mins * random.uniform(0.1, 0.4)))
        actual_arr_dt = sched_dep_dt + timedelta(hours=6, minutes=delay_mins)

        records.append({
            "journey_id": f"JRN-{i+10001}",
            "journey_date": j_date.strftime("%Y-%m-%d"),
            "train_number": train_num,
            "train_name": route["train_name"],
            "category_id": cat_id,
            "category_name": route["category_name"],
            "scheduled_departure": sched_dep_dt.strftime("%H:%M"),
            "actual_departure": actual_dep_dt.strftime("%H:%M"),
            "scheduled_arrival": (sched_dep_dt + timedelta(hours=6)).strftime("%H:%M"),
            "actual_arrival": actual_arr_dt.strftime("%H:%M"),
            "delay_minutes": delay_mins,
            "is_cancelled": 1 if is_cancelled else 0,
            "month": month,
            "day_of_week": day_of_week,
            "track_type_single": is_single_track,
            "junction_count": junctions,
            "historical_ontime_pct": hist_ontime,
            "is_fog_season": is_fog,
            "is_monsoon_season": is_monsoon,
            "is_festival_window": is_festival,
            "nlp_disruption_sentiment": round(float(nlp_chatter), 4),
            "risk_label": target_class
        })

    df = pd.DataFrame(records)
    csv_path = os.path.join(DATA_DIR, "train_delays.csv")
    df.to_csv(csv_path, index=False)
    print(f"Generated {len(df)} synthetic journey records saved to {csv_path}")
    print("Class distribution:")
    print(df["risk_label"].value_counts(normalize=True).sort_index())
    return df

if __name__ == "__main__":
    generate_synthetic_data()
