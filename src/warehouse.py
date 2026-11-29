
import sqlite3
from pathlib import Path

import pandas as pd

from logger_config import get_logger


logger = get_logger("AdSync.Warehouse")

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_DIR = PROJECT_ROOT / "data" / "warehouse"

DATABASE_PATH = DATABASE_DIR / "adsync.db"

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "campaign_metrics.csv"
)

REQUIRED_COLUMNS = [
    "campaign_id",
    "platform",
    "impressions",
    "clicks",
    "total_spend",
    "CTR",
    "CPM",
]


def create_database():

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS campaign_metrics (

                campaign_id TEXT NOT NULL,
                platform TEXT NOT NULL,

                impressions INTEGER NOT NULL,
                clicks INTEGER NOT NULL,

                total_spend REAL NOT NULL,
                CTR REAL NOT NULL,
                CPM REAL NOT NULL,

                PRIMARY KEY (campaign_id, platform)
            )
        """)

        connection.commit()

    logger.info(
        "SQLite database initialized: %s",
        DATABASE_PATH
    )


def load_campaign_metrics(csv_path=None):

    source_path = Path(csv_path) if csv_path else CSV_PATH

    if not source_path.exists():
        raise FileNotFoundError(
            f"Campaign metrics CSV not found: {source_path}"
        )

    df = pd.read_csv(source_path)

    if df.empty:
        raise ValueError("Campaign metrics CSV is empty.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    if df.isnull().any().any():
        raise ValueError(
            "Campaign metrics contain null values."
        )

    if df.duplicated(
        subset=["campaign_id", "platform"]
    ).any():
        raise ValueError(
            "Duplicate campaign-platform combinations found."
        )

    numeric_columns = [
        "impressions",
        "clicks",
        "total_spend",
        "CTR",
        "CPM",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

    if (df[["impressions", "clicks"]] < 0).any().any():
        raise ValueError("Negative impressions or clicks found.")

    if (df[["total_spend", "CTR", "CPM"]] < 0).any().any():
        raise ValueError("Negative metric values found.")

    if (df["clicks"] > df["impressions"]).any():
        raise ValueError("Clicks cannot exceed impressions.")

    create_database()

    records = list(
        df.itertuples(index=False, name=None)
    )

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.executemany("""
            INSERT INTO campaign_metrics (
                campaign_id,
                platform,
                impressions,
                clicks,
                total_spend,
                CTR,
                CPM
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(campaign_id, platform)
            DO UPDATE SET

                impressions = excluded.impressions,
                clicks = excluded.clicks,
                total_spend = excluded.total_spend,
                CTR = excluded.CTR,
                CPM = excluded.CPM
        """, records)

        connection.commit()

    logger.info(
        "Successfully loaded %s campaign-platform records.",
        len(records)
    )

    logger.info(
        "Database location: %s",
        DATABASE_PATH
    )

    return len(records)


if __name__ == "__main__":

    load_campaign_metrics()
