# sql_runner.py
# Runs all our SQL queries and prints the results
# Think of this like opening DBeaver or Azure Data Studio
# but from Python

import pandas as pd
import sqlite3

conn = sqlite3.connect('nhs_kpi.db')

queries = {
    'Trust KPI Scorecard'      : 'sql/kpi_queries.sql',
    'Executive Report'         : 'sql/executive_report.sql',
}

for name, filepath in queries.items():
    print(f"\n{'='*60}")
    print(f"  {name}")
    print(f"{'='*60}")

    with open(filepath, 'r') as f:
        sql = f.read()

    # Each file may have multiple queries separated by semicolons
    # We run just the first one for the preview
    first_query = [q.strip() for q in sql.split(';') if q.strip()][0]

    df = pd.read_sql(first_query, conn)
    print(df.head(5).to_string(index=False))
    print(f"\n  Total rows: {len(df)}")

conn.close()