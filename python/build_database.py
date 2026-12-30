"""Create data/insurance.db from the cleaned CSVs and sql/00_schema.sql."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "cleaned"
DB_PATH = ROOT / "data" / "insurance.db"
SCHEMA_PATH = ROOT / "sql" / "00_schema.sql"

TABLES = ["products", "agents", "customers", "leads", "policies", "claims", "renewals"]


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(schema_sql)
        for table in TABLES:
            frame = pd.read_csv(CLEAN_DIR / f"{table}.csv")
            frame.to_sql(table, conn, if_exists="append", index=False)
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"Loaded {table}: {count:,} rows")
        conn.commit()
    finally:
        conn.close()

    print(f"Database ready: {DB_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
