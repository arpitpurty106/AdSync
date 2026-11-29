
from pathlib import Path

from transform import transform_data
from logger_config import get_logger
from warehouse import load_campaign_metrics


logger = get_logger("AdSync.ETL")

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "ad_events.csv"

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "campaign_metrics.csv"
)


def main():

    logger.info("ETL pipeline started.")

    try:

        if not INPUT_FILE.exists():
            raise FileNotFoundError(
                f"Input file not found: {INPUT_FILE}"
            )

        logger.info("Input file found: %s", INPUT_FILE)

        transform_data(
            str(INPUT_FILE),
            str(OUTPUT_FILE)
        )

        logger.info("ETL transformation completed successfully.")

        if not OUTPUT_FILE.exists():
            raise FileNotFoundError(
                f"Output file not found: {OUTPUT_FILE}"
            )

        logger.info(
            "Output file size: %s bytes",
            OUTPUT_FILE.stat().st_size
        )

        logger.info("Starting SQLite warehouse loading.")

        loaded_records = load_campaign_metrics(
            str(OUTPUT_FILE)
        )

        logger.info(
            "Warehouse loading completed. Records processed: %s",
            loaded_records
        )

        logger.info("ETL pipeline completed successfully.")

    except Exception:

        logger.exception("ETL pipeline failed.")
        raise


if __name__ == "__main__":
    main()
