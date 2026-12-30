PYTHON ?= python3
NOTEBOOK = notebooks/01_eda_and_analysis.ipynb

.PHONY: all generate clean db sql notebook reports

all: generate clean db sql notebook reports

generate:
	$(PYTHON) python/generate_data.py

clean:
	$(PYTHON) python/clean_validate.py

db:
	$(PYTHON) python/build_database.py

sql:
	$(PYTHON) python/run_sql.py

notebook:
	$(PYTHON) python/create_notebook.py
	$(PYTHON) -m nbconvert --to notebook --execute --inplace $(NOTEBOOK) --ExecutePreprocessor.timeout=300

reports:
	$(PYTHON) python/export_powerbi.py
	$(PYTHON) python/write_insights.py
