
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "warehouse" / "adsync.db"


def get_connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    return sqlite3.connect(DB_PATH)


def get_campaigns():
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT DISTINCT campaign_id
            FROM campaign_metrics
            ORDER BY campaign_id
            """,
            conn
        )["campaign_id"].tolist()


def get_platforms():
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT DISTINCT platform
            FROM campaign_metrics
            ORDER BY platform
            """,
            conn
        )["platform"].tolist()


def get_campaign_analytics(
    campaign=None,
    platform=None
):
    query = """
        SELECT
            campaign_id,
            platform,
            SUM(impressions) AS impressions,
            SUM(clicks) AS clicks,
            SUM(total_spend) AS total_spend,
            CASE
                WHEN SUM(impressions) > 0
                THEN SUM(clicks) * 100.0 / SUM(impressions)
                ELSE 0
            END AS CTR,
            CASE
                WHEN SUM(impressions) > 0
                THEN SUM(total_spend) * 1000.0
                     / SUM(impressions)
                ELSE 0
            END AS CPM,
            CASE
                WHEN SUM(clicks) > 0
                THEN SUM(total_spend) / SUM(clicks)
                ELSE 0
            END AS CPC
        FROM campaign_metrics
        WHERE 1=1
    """

    params = []

    if campaign and campaign != "All":
        query += " AND campaign_id = ?"
        params.append(campaign)

    if platform and platform != "All":
        query += " AND platform = ?"
        params.append(platform)

    query += """
        GROUP BY campaign_id, platform
        ORDER BY total_spend DESC
    """

    with get_connection() as conn:
        return pd.read_sql_query(
            query,
            conn,
            params=params
        )


def get_platform_analytics():
    query = """
        SELECT
            platform,
            SUM(impressions) AS impressions,
            SUM(clicks) AS clicks,
            SUM(total_spend) AS total_spend,
            CASE
                WHEN SUM(impressions) > 0
                THEN SUM(clicks) * 100.0 / SUM(impressions)
                ELSE 0
            END AS CTR,
            CASE
                WHEN SUM(impressions) > 0
                THEN SUM(total_spend) * 1000.0
                     / SUM(impressions)
                ELSE 0
            END AS CPM,
            CASE
                WHEN SUM(clicks) > 0
                THEN SUM(total_spend) / SUM(clicks)
                ELSE 0
            END AS CPC
        FROM campaign_metrics
        GROUP BY platform
        ORDER BY total_spend DESC
    """

    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_total_metrics(campaign_df):
    if campaign_df.empty:
        return {
            "campaigns": 0,
            "impressions": 0,
            "clicks": 0,
            "spend": 0.0,
            "ctr": 0.0,
            "cpm": 0.0,
            "cpc": 0.0
        }

    impressions = campaign_df["impressions"].sum()
    clicks = campaign_df["clicks"].sum()
    spend = campaign_df["total_spend"].sum()

    return {
        "campaigns": campaign_df["campaign_id"].nunique(),
        "impressions": int(impressions),
        "clicks": int(clicks),
        "spend": float(spend),
        "ctr": clicks / impressions * 100
        if impressions else 0,
        "cpm": spend / impressions * 1000
        if impressions else 0,
        "cpc": spend / clicks if clicks else 0
    }
