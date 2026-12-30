"""Run every numbered SQL query against data/insurance.db and save CSV results."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "insurance.db"
SQL_DIR = ROOT / "sql"
RESULTS_DIR = SQL_DIR / "results"


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError("Database not found. Run python/build_database.py first.")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    query_files = sorted(
        path for path in SQL_DIR.glob("[0-9][0-9]_*.sql") if not path.name.startswith("00_")
    )
    if not query_files:
        raise FileNotFoundError("No numbered SQL files found in sql/.")

    conn = sqlite3.connect(DB_PATH)
    try:
        for path in query_files:
            sql = path.read_text(encoding="utf-8")
            frame = pd.read_sql_query(sql, conn)
            out = RESULTS_DIR / f"{path.stem}.csv"
            frame.to_csv(out, index=False)
            print(f"{path.name}: {len(frame):,} rows -> {out.relative_to(ROOT)}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
