
import pandas as pd
import numpy as np
import uuid
import random
from datetime import datetime, timedelta
from pathlib import Path

# Make results reproducible
random.seed(42)
np.random.seed(42)

# Project settings
TOTAL_EVENTS = 5000

CAMPAIGNS = [
    "CAMP_001",
    "CAMP_002",
    "CAMP_003",
    "CAMP_004",
    "CAMP_005"
]

PLATFORMS = [
    "CTV",
    "Mobile",
    "Desktop",
    "In-Car"
]

# Campaign CPM rates
CAMPAIGN_CPM = {
    "CAMP_001": 12.5,
    "CAMP_002": 15.0,
    "CAMP_003": 10.0,
    "CAMP_004": 18.0,
    "CAMP_005": 14.5
}

# Platform distribution
PLATFORM_WEIGHTS = [0.20, 0.35, 0.30, 0.15]

# Generate advertising events
events = []

start_date = datetime.now() - timedelta(days=7)

for i in range(TOTAL_EVENTS):

    campaign = random.choice(CAMPAIGNS)

    platform = random.choices(
        PLATFORMS,
        weights=PLATFORM_WEIGHTS,
        k=1
    )[0]

    # 2% approximate click probability
    event_type = random.choices(
        ["impression", "click"],
        weights=[0.98, 0.02],
        k=1
    )[0]

    timestamp = start_date + timedelta(
        seconds=random.randint(0, 7 * 24 * 60 * 60)
    )

    # Cost is recorded for impressions
    cost = 0

    if event_type == "impression":
        cost = CAMPAIGN_CPM[campaign] / 1000

    events.append({
        "event_id": str(uuid.uuid4()),
        "event_timestamp": timestamp,
        "campaign_id": campaign,
        "platform": platform,
        "event_type": event_type,
        "cost": round(cost, 6)
    })

# Convert to DataFrame
df = pd.DataFrame(events)

# Sort by timestamp
df = df.sort_values("event_timestamp")

# Save CSV
output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "ad_events.csv"

df.to_csv(output_file, index=False)

print("AdSync data generation completed!")
print("Total events:", len(df))
print("Unique campaigns:", df["campaign_id"].nunique())
print("Platforms:", df["platform"].nunique())
print("Event distribution:")
print(df["event_type"].value_counts())
print("Saved to:", output_file)
