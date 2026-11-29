
from datetime import datetime
from pathlib import Path
import json
import logging
import subprocess
import sys

import pandas as pd

from airflow import DAG
from airflow.operators.python import (
    PythonOperator,
    BranchPythonOperator,
)


# ==========================================
# PROJECT PATHS AND LOGGING
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.logger_config import get_logger

logger = get_logger("AdSync.Airflow")

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "ad_events.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

QUALITY_REPORT_PATH = PROCESSED_DIR / "quality_report.json"


# ==========================================
# FAILURE CALLBACK
# ==========================================

def task_failure_alert(context):

    task_instance = context.get("task_instance")

    if task_instance:

        logger.error(
            "TASK FAILED | DAG: %s | TASK: %s | RUN: %s",
            task_instance.dag_id,
            task_instance.task_id,
            task_instance.run_id,
        )

    exception = context.get("exception")

    if exception:
        logger.error(
            "Failure reason: %s",
            exception,
            exc_info=(
                type(exception),
                exception,
                exception.__traceback__,
            ),
        )


# ==========================================
# TASK 1: EXTRACT AD EVENTS
# ==========================================

def extract_ad_events():

    logger.info("Starting data extraction.")

    if not RAW_DATA_PATH.exists():

        raise FileNotFoundError(
            f"Raw data file not found: {RAW_DATA_PATH}"
        )

    logger.info(
        "Raw data file found: %s",
        RAW_DATA_PATH
    )

    logger.info(
        "Raw data file size: %s bytes",
        RAW_DATA_PATH.stat().st_size
    )

    return str(RAW_DATA_PATH)


# ==========================================
# TASK 2: DATA QUALITY VALIDATION
# ==========================================

def validate_ad_events():

    logger.info("Starting data quality validation.")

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

        logger.info(
            "Loaded %s records for validation.",
            len(df)
        )

        if df.empty:

            report["errors"].append(
                "Dataset is empty."
            )

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:

            report["errors"].append(
                f"Missing columns: {missing_columns}"
            )

        if not missing_columns and not df.empty:

            null_counts = df[required_columns].isnull().sum()

            for column, count in null_counts.items():

                if count > 0:

                    report["errors"].append(
                        f"{column} contains {count} null values."
                    )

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

        if report["errors"]:

            report["status"] = "REJECTED"

            next_task = "reject_ad_events"

            logger.warning(
                "Data quality validation rejected the dataset."
            )

        else:

            report["status"] = "PASSED"

            next_task = "transform_campaign_metrics"

            logger.info(
                "Data quality validation passed."
            )

    except Exception as error:

        report["status"] = "REJECTED"

        report["errors"].append(str(error))

        next_task = "reject_ad_events"

        logger.exception(
            "Data quality validation encountered an error."
        )

    with open(
        QUALITY_REPORT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    logger.info(
        "Quality report saved: %s",
        QUALITY_REPORT_PATH
    )

    logger.info(
        "Validation summary: %s",
        json.dumps(report)
    )

    return next_task


# ==========================================
# TASK 3A: TRANSFORM VALID DATA
# ==========================================

def transform_campaign_metrics():

    logger.info("Starting campaign metrics transformation.")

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

    logger.info(
        "Campaign metrics transformation completed successfully."
    )


# ==========================================
# TASK 3B: REJECT INVALID DATA
# ==========================================

def reject_ad_events():

    logger.warning("DATA QUALITY CHECK FAILED.")

    if QUALITY_REPORT_PATH.exists():

        with open(
            QUALITY_REPORT_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            report = json.load(file)

        logger.warning(
            "Rejected data report: %s",
            json.dumps(report)
        )

    else:

        logger.error(
            "Data rejected. Quality report unavailable."
        )


# ==========================================
# DAG CONFIGURATION
# ==========================================

default_args = {
    "owner": "adsync",
    "retries": 2,
    "retry_delay": __import__("datetime").timedelta(minutes=2),
    "on_failure_callback": task_failure_alert,
}


# ==========================================
# DAG DEFINITION
# ==========================================

with DAG(

    dag_id="adsync_daily_pipeline",

    default_args=default_args,

    description=(
        "Daily AdTech ETL pipeline with "
        "data quality validation and execution logging"
    ),

    start_date=datetime(2026, 11, 28),

    schedule="@daily",

    catchup=False,

    tags=["adsync", "adtech", "etl", "monitoring"],

) as dag:

    extract_task = PythonOperator(
        task_id="extract_ad_events",
        python_callable=extract_ad_events,
    )

    validation_task = BranchPythonOperator(
        task_id="validate_ad_events",
        python_callable=validate_ad_events,
    )

    transform_task = PythonOperator(
        task_id="transform_campaign_metrics",
        python_callable=transform_campaign_metrics,
    )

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
