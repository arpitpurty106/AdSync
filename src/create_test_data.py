
import pandas as pd
import uuid
from pathlib import Path

# Load original Day 2 dataset
df = pd.read_csv("data/raw/ad_events.csv")

# Create 20 duplicate records
duplicates = df.sample(n=20, random_state=42).copy()

# Create 20 invalid records
invalid_records = []

for i in range(20):
    row = df.iloc[i].copy()
    row["event_id"] = str(uuid.uuid4())

    # Introduce different data quality problems
    if i < 4:
        row["campaign_id"] = None

    elif i < 8:
        row["platform"] = "Unknown"

    elif i < 12:
        row["event_type"] = "Invalid_Event"

    elif i < 16:
        row["cost"] = -10

    else:
        row["event_timestamp"] = "invalid_timestamp"

    invalid_records.append(row)

invalid_df = pd.DataFrame(invalid_records)

# Combine original, duplicate and invalid records
dirty_df = pd.concat(
    [df, duplicates, invalid_df],
    ignore_index=True
)

# Shuffle records
dirty_df = dirty_df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

# Save test dataset
output = Path("data/raw/ad_events_test.csv")
dirty_df.to_csv(output, index=False)

print("Test dataset created successfully!")
print("Original records:", len(df))
print("Duplicate records added:", len(duplicates))
print("Invalid records added:", len(invalid_df))
print("Total test records:", len(dirty_df))
print("Saved to:", output)
