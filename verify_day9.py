
import sqlite3

conn = sqlite3.connect("data/warehouse/adsync.db")

print("\n===== DATABASE TABLES =====")

tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print(tables)

print("\n===== CAMPAIGN METRICS COLUMNS =====")

columns = conn.execute(
    "PRAGMA table_info(campaign_metrics)"
).fetchall()

for column in columns:
    print(column[1])

print("\n===== RECORD COUNT =====")

count = conn.execute(
    "SELECT COUNT(*) FROM campaign_metrics"
).fetchone()[0]

print("Total records:", count)

conn.close()

print("\nDATABASE VERIFICATION COMPLETED!")
