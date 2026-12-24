"""Run one of the episode's SQL files on the sample data with DuckDB.

Usage: python episodes/01-when-joins-stop/run_sql.py q1_referrals.sql
"""
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
SAMPLE = HERE.parents[1] / "data" / "sample"

con = duckdb.connect()
for csv in SAMPLE.glob("*.csv"):
    con.execute(f"CREATE TABLE {csv.stem} AS SELECT * FROM read_csv('{csv.as_posix()}')")

con.sql((HERE / sys.argv[1]).read_text(encoding="utf-8")).show(max_rows=20)
