
# AdSync – Advertising Analytics & ETL Platform

AdSync is an end-to-end Data Engineering project that
processes advertising campaign events, validates data,
calculates performance metrics, stores results in a
SQLite warehouse and displays insights through an
interactive analytics dashboard.

## Tech Stack

- Python
- Pandas
- SQL
- SQLite
- Apache Airflow
- Streamlit
- Plotly
- Git and GitHub

## Architecture

Raw Advertising Events
        |
        v
Data Validation
        |
        v
Data Transformation
        |
        v
ETL Pipeline
        |
        v
SQLite Data Warehouse
        |
        v
Campaign Analytics
        |
        v
Streamlit Dashboard

## Features

1. Advertising event data generation.
2. Data validation and quality checks.
3. Data cleaning and transformation.
4. CTR, CPM and CPC calculations.
5. Campaign and platform analytics.
6. SQLite warehouse integration.
7. Duplicate-safe data loading.
8. Apache Airflow orchestration.
9. Interactive campaign dashboard.
10. Performance insights and CSV export.

## Project Structure

- dags/: Airflow DAGs
- src/: ETL and dashboard modules
- data/raw/: Raw advertising events
- data/processed/: Processed analytics
- data/warehouse/: SQLite database
- tests/: Project tests
- app.py: Streamlit dashboard

## Installation

Clone the repository:

    git clone YOUR_GITHUB_REPOSITORY_URL

Navigate to the project:

    cd AdSync

Create a virtual environment:

    python -m venv venv

Activate it:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Run ETL

    python src/run_etl.py

## Run Dashboard

    streamlit run app.py

## Dashboard

The dashboard provides:

- Campaign KPIs
- Platform comparison
- CTR, CPM and CPC
- Campaign performance charts
- Automated performance insights
- CSV report downloads

## Future Improvements

- Amazon Redshift integration
- AWS S3 data storage
- Cloud deployment
- Automated email reporting
- Real-time advertising event ingestion

## Author

Arpit Purty

B.Tech CSE (Data Science)
KIIT
