# ============================================================
# PolicyPulse — Makefile
# ============================================================

.PHONY: setup etl train dashboard api test lint clean all

# --- Setup ---
setup:
	pip install -r requirements.txt
	python -m spacy download en_core_web_sm
	@echo "✅ Setup complete"

# --- ETL ---
etl:
	python -m etl.ingest_mgnrega
	python -m etl.ingest_budget
	python -m etl.ingest_rainfall
	python -m etl.ingest_news
	python -m etl.clean
	python -m etl.join
	@echo "✅ ETL pipeline complete"

# --- Train Models ---
train:
	python -m ml.layer2_transition.train
	@echo "✅ Model training complete"

# --- Dashboard ---
dashboard:
	streamlit run dashboard/app.py --server.port 8501

# --- API ---
api:
	uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# --- Tests ---
test:
	pytest tests/ -v --cov=ml --cov=etl --cov=backend --cov-report=html

# --- Lint ---
lint:
	ruff check .
	ruff format --check .

# --- Format ---
format:
	ruff format .

# --- Clean ---
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	rm -rf htmlcov .coverage
	rm -rf data/processed/*.csv data/processed/*.parquet
	@echo "✅ Cleaned"

# --- Full Pipeline ---
all: setup etl train
	@echo "✅ Full pipeline complete — run 'make dashboard' to launch"
