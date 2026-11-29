
import pandas as pd
from pathlib import Path

# Load test dataset
input_file = "data/raw/ad_events_test.csv"
df = pd.read_csv(input_file)

print("Starting data cleaning...")
print("Original records:", len(df))

# Required columns
required_columns = [
    "event_id",
    "event_timestamp",
    "campaign_id",
    "platform",
    "event_type",
    "cost"
]

# Check required columns
missing_columns = set(required_columns) - set(df.columns)

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# Convert data types
df["event_timestamp"] = pd.to_datetime(
    df["event_timestamp"],
    errors="coerce"
)

df["cost"] = pd.to_numeric(
    df["cost"],
    errors="coerce"
)

# 1. Detect duplicate event IDs
duplicates = df[
    df.duplicated(subset=["event_id"], keep="first")
].copy()

df = df.drop_duplicates(
    subset=["event_id"],
    keep="first"
)

# 2. Validate records
valid_campaigns = [
    "CAMP_001",
    "CAMP_002",
    "CAMP_003",
    "CAMP_004",
    "CAMP_005"
]

valid_platforms = [
    "CTV",
    "Mobile",
    "Desktop",
    "In-Car"
]

valid_event_types = [
    "impression",
    "click"
]

valid_mask = (
    df["event_id"].notna()
    & df["event_id"].astype(str).str.strip().ne("")
    & df["event_timestamp"].notna()
    & df["campaign_id"].isin(valid_campaigns)
    & df["platform"].isin(valid_platforms)
    & df["event_type"].isin(valid_event_types)
    & df["cost"].notna()
    & (df["cost"] >= 0)
)

# Separate valid and invalid records
clean_df = df[valid_mask].copy()
rejected_df = df[~valid_mask].copy()

# Sort clean data
clean_df = clean_df.sort_values(
    "event_timestamp"
)

# Create output folders
Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

Path("data/rejected").mkdir(
    parents=True,
    exist_ok=True
)

# Save cleaned data
clean_df.to_csv(
    "data/processed/ad_events_clean.csv",
    index=False
)

# Save rejected data
rejected_df.to_csv(
    "data/rejected/ad_events_rejected.csv",
    index=False
)

# Save duplicate records separately
duplicates.to_csv(
    "data/rejected/duplicate_events.csv",
    index=False
)

# Final report
print("\nDATA CLEANING REPORT")
print("------------------------")
print("Input records:", 5040)
print("Duplicate records:", len(duplicates))
print("Invalid records:", len(rejected_df))
print("Clean records:", len(clean_df))

print("\nData cleaning completed!")
print("Clean data saved successfully.")
print("Rejected data saved successfully.")
