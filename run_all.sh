#!/usr/bin/env bash
# Rebuild the synthetic dataset, SQLite database, SQL results, notebook, and reports.
set -euo pipefail
cd "$(dirname "$0")"

python3 python/generate_data.py
python3 python/clean_validate.py
python3 python/build_database.py
python3 python/run_sql.py
python3 python/create_notebook.py
python3 -m nbconvert --to notebook --execute --inplace notebooks/01_eda_and_analysis.ipynb --ExecutePreprocessor.timeout=300
python3 python/export_powerbi.py
python3 python/write_insights.py

echo "Pipeline complete."
