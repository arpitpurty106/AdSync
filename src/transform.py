
import pandas as pd
from pathlib import Path


def transform_data(input_file, output_file):

    # ==========================
    # EXTRACT
    # ==========================
    df = pd.read_csv(input_file)

    print("Raw data loaded:", len(df))

    # ==========================
    # TRANSFORM - DATA CLEANING
    # ==========================

    df["event_timestamp"] = pd.to_datetime(
        df["event_timestamp"],
        errors="coerce"
    )

    df["cost"] = pd.to_numeric(
        df["cost"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "event_timestamp",
            "campaign_id",
            "platform",
            "event_type",
            "cost"
        ]
    )

    df = df.drop_duplicates(subset=["event_id"])

    # ==========================
    # CAMPAIGN + PLATFORM METRICS
    # ==========================

    metrics = df.groupby(
        ["campaign_id", "platform"]
    ).agg(
        impressions=("event_type",
                     lambda x: (x == "impression").sum()),

        clicks=("event_type",
                lambda x: (x == "click").sum()),

        total_spend=("cost", "sum")
    ).reset_index()

    # ==========================
    # CALCULATE CTR
    # ==========================

    metrics["CTR"] = (
        metrics["clicks"] /
        metrics["impressions"].replace(0, pd.NA)
    ) * 100

    metrics["CTR"] = metrics["CTR"].fillna(0)

    # ==========================
    # CALCULATE CPM
    # ==========================

    metrics["CPM"] = (
        metrics["total_spend"] /
        metrics["impressions"].replace(0, pd.NA)
    ) * 1000

    metrics["CPM"] = metrics["CPM"].fillna(0)

    # ==========================
    # LOAD
    # ==========================

    Path(output_file).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    metrics.to_csv(output_file, index=False)

    print("\nETL completed successfully!")

    print("\nCampaign + Platform Metrics:")
    print(metrics)

    print("\nTotal campaign-platform records:", len(metrics))

    return metrics
