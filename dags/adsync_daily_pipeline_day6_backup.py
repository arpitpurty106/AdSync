
from datetime import datetime
from pathlib import Path
import json
import subprocess
import sys

import pandas as pd

from airflow import DAG
from airflow.operators.python import (
    PythonOperator,
    BranchPythonOperator,
)


# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "ad_events.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

QUALITY_REPORT_PATH = PROCESSED_DIR / "quality_report.json"


# ==========================================
# TASK 1: EXTRACT AD EVENTS
# ==========================================

def extract_ad_events():

    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Raw data file not found: {RAW_DATA_PATH}"
        )

    print(f"Raw data file found: {RAW_DATA_PATH}")

    return str(RAW_DATA_PATH)


# ==========================================
# TASK 2: DATA QUALITY VALIDATION
# ==========================================

def validate_ad_events():

    required_columns = [
        "event_id",
        "event_timestamp",
        "campaign_id",
        "platform",
        "event_type",
        "cost",
    ]

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "status": "PENDING",
        "total_records": 0,
        "errors": [],
    }

    try:

        df = pd.read_csv(RAW_DATA_PATH)

        report["total_records"] = len(df)

        # Check empty dataset
        if df.empty:
            report["errors"].append(
                "Dataset is empty."
            )

        # Check required columns
        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            report["errors"].append(
                f"Missing columns: {missing_columns}"
            )

        # Perform validation if required columns exist
        if not missing_columns and not df.empty:

            # Check missing values
            null_counts = df[required_columns].isnull().sum()

            for column, count in null_counts.items():

                if count > 0:
                    report["errors"].append(
                        f"{column} contains {count} null values."
                    )

            # Check timestamp validity
            timestamps = pd.to_datetime(
                df["event_timestamp"],
                errors="coerce"
            )

            invalid_timestamps = int(
                timestamps.isnull().sum()
            )

            if invalid_timestamps > 0:
                report["errors"].append(
                    f"{invalid_timestamps} invalid timestamps."
                )

            # Check cost validity
            costs = pd.to_numeric(
                df["cost"],
                errors="coerce"
            )

            invalid_costs = int(
                (costs.isnull() | (costs < 0)).sum()
            )

            if invalid_costs > 0:
                report["errors"].append(
                    f"{invalid_costs} invalid or negative cost values."
                )

        # Decide the next task
        if report["errors"]:

            report["status"] = "REJECTED"

            next_task = "reject_ad_events"

        else:

            report["status"] = "PASSED"

            next_task = "transform_campaign_metrics"

    except Exception as error:

        report["status"] = "REJECTED"

        report["errors"].append(str(error))

        next_task = "reject_ad_events"

    # Save quality report
    with open(QUALITY_REPORT_PATH, "w") as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("DATA QUALITY REPORT:")

    print(
        json.dumps(
            report,
            indent=4
        )
    )

    return next_task


# ==========================================
# TASK 3A: TRANSFORM VALID DATA
# ==========================================

def transform_campaign_metrics():

    etl_script = PROJECT_ROOT / "src" / "run_etl.py"

    if not etl_script.exists():
        raise FileNotFoundError(
            f"ETL script not found: {etl_script}"
        )

    subprocess.run(
        [sys.executable, str(etl_script)],
        cwd=str(PROJECT_ROOT),
        check=True
    )

    print(
        "Campaign metrics transformation completed successfully."
    )


# ==========================================
# TASK 3B: REJECT INVALID DATA
# ==========================================

def reject_ad_events():

    if QUALITY_REPORT_PATH.exists():

        with open(QUALITY_REPORT_PATH, "r") as file:

            report = json.load(file)

        print("DATA QUALITY CHECK FAILED")

        print(
            json.dumps(
                report,
                indent=4
            )
        )

    else:

        print("Data rejected. Quality report unavailable.")


# ==========================================
# DAG CONFIGURATION
# ==========================================

default_args = {
    "owner": "adsync",
    "retries": 1,
}


with DAG(

    dag_id="adsync_daily_pipeline",

    default_args=default_args,

    description="Daily AdTech ETL pipeline with data quality branching",

    start_date=datetime(2026, 11, 28),

    schedule="@daily",

    catchup=False,

    tags=["adsync", "adtech", "etl"],

) as dag:

    # Extract task
    extract_task = PythonOperator(
        task_id="extract_ad_events",
        python_callable=extract_ad_events,
    )

    # Quality validation and branching task
    validation_task = BranchPythonOperator(
        task_id="validate_ad_events",
        python_callable=validate_ad_events,
    )

    # Valid data transformation task
    transform_task = PythonOperator(
        task_id="transform_campaign_metrics",
        python_callable=transform_campaign_metrics,
    )

    # Invalid data rejection task
    reject_task = PythonOperator(
        task_id="reject_ad_events",
        python_callable=reject_ad_events,
    )

    # ======================================
    # TASK DEPENDENCIES
    # ======================================

    extract_task >> validation_task

    validation_task >> [
        transform_task,
        reject_task
    ]
