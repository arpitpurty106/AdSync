
import sqlite3
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "warehouse" / "adsync.db"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

TABLE_NAME = "campaign_metrics"


# --------------------------------------------------
# LOAD DATA FROM SQLITE
# --------------------------------------------------

def load_campaign_data():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    connection = sqlite3.connect(DB_PATH)

    try:
        df = pd.read_sql_query(
            f"SELECT * FROM {TABLE_NAME}",
            connection
        )
    finally:
        connection.close()

    required_columns = [
        "campaign_id",
        "platform",
        "impressions",
        "clicks",
        "total_spend"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required database columns: {missing}"
        )

    if df.empty:
        raise ValueError("No campaign data found in database.")

    return df


# --------------------------------------------------
# CALCULATE ADVANCED METRICS
# --------------------------------------------------

def calculate_metrics(df):

    df = df.copy()

    numeric_columns = [
        "impressions",
        "clicks",
        "total_spend"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

    if (df[numeric_columns] < 0).any().any():
        raise ValueError("Negative campaign metrics detected.")

    if (df["clicks"] > df["impressions"]).any():
        raise ValueError(
            "Clicks cannot exceed impressions."
        )

    # Cost Per Click
    df["CPC"] = (
        df["total_spend"] /
        df["clicks"].replace(0, float("nan"))
    )

    # Click Through Rate (%)
    df["CTR"] = (
        df["clicks"] /
        df["impressions"].replace(0, float("nan"))
    ) * 100

    # Cost Per Mille
    df["CPM"] = (
        df["total_spend"] /
        df["impressions"].replace(0, float("nan"))
    ) * 1000

    return df


# --------------------------------------------------
# CAMPAIGN LEVEL ANALYTICS
# --------------------------------------------------

def generate_campaign_analytics(df):

    campaign = (
        df.groupby("campaign_id", as_index=False)
        .agg({
            "impressions": "sum",
            "clicks": "sum",
            "total_spend": "sum"
        })
    )

    campaign["CTR"] = (
        campaign["clicks"] /
        campaign["impressions"].replace(0, float("nan"))
    ) * 100

    campaign["CPM"] = (
        campaign["total_spend"] /
        campaign["impressions"].replace(0, float("nan"))
    ) * 1000

    campaign["CPC"] = (
        campaign["total_spend"] /
        campaign["clicks"].replace(0, float("nan"))
    )

    campaign = campaign.sort_values(
        by=["clicks", "CTR"],
        ascending=[False, False]
    )

    campaign["campaign_rank"] = range(
        1, len(campaign) + 1
    )

    return campaign


# --------------------------------------------------
# PLATFORM LEVEL ANALYTICS
# --------------------------------------------------

def generate_platform_analytics(df):

    platform = (
        df.groupby("platform", as_index=False)
        .agg({
            "impressions": "sum",
            "clicks": "sum",
            "total_spend": "sum"
        })
    )

    platform["CTR"] = (
        platform["clicks"] /
        platform["impressions"].replace(0, float("nan"))
    ) * 100

    platform["CPM"] = (
        platform["total_spend"] /
        platform["impressions"].replace(0, float("nan"))
    ) * 1000

    platform["CPC"] = (
        platform["total_spend"] /
        platform["clicks"].replace(0, float("nan"))
    )

    return platform.sort_values(
        by="total_spend",
        ascending=False
    )


# --------------------------------------------------
# SAVE ANALYTICS REPORTS
# --------------------------------------------------

def save_reports(campaign, platform):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    campaign_path = (
        OUTPUT_DIR / "campaign_analytics.csv"
    )

    platform_path = (
        OUTPUT_DIR / "platform_analytics.csv"
    )

    top_campaigns_path = (
        OUTPUT_DIR / "top_campaigns.csv"
    )

    campaign.to_csv(
        campaign_path,
        index=False
    )

    platform.to_csv(
        platform_path,
        index=False
    )

    campaign.head(5).to_csv(
        top_campaigns_path,
        index=False
    )

    print("\nAnalytics reports saved successfully!")

    print(f"Campaign report: {campaign_path}")
    print(f"Platform report: {platform_path}")
    print(f"Top campaigns: {top_campaigns_path}")


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():

    print("=" * 55)
    print("              AdSync Advanced Analytics")
    print("=" * 55)

    print("\nLoading campaign data from SQLite...")

    df = load_campaign_data()

    print(f"Records loaded: {len(df)}")

    print("\nCalculating advanced metrics...")

    df = calculate_metrics(df)

    print("\nGenerating campaign analytics...")

    campaign = generate_campaign_analytics(df)

    print("\nGenerating platform analytics...")

    platform = generate_platform_analytics(df)

    print("\nTOP 5 CAMPAIGNS")
    print("-" * 55)

    print(
        campaign.head(5).to_string(
            index=False
        )
    )

    print("\nPLATFORM PERFORMANCE")
    print("-" * 55)

    print(
        platform.to_string(
            index=False
        )
    )

    save_reports(
        campaign,
        platform
    )

    print("\n" + "=" * 55)
    print("ADVANCED ANALYTICS COMPLETED SUCCESSFULLY!")
    print("=" * 55)


if __name__ == "__main__":
    main()
