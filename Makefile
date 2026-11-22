# Local gate (RULES.md §5). CI runs the same targets (.github/workflows/checks.yml).
# PY is the Python that has python_app/requirements-dev.txt installed (your .venv).
PY ?= python3
RSCRIPT ?= Rscript

.PHONY: check check-python check-r security perf

check: check-python check-r

check-python:
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .
	$(PY) -m pytest

check-r:
	$(RSCRIPT) r/sentinelstats/tests/run_tests.R

security:
	gitleaks git --no-banner --redact .

perf:
	@echo "Not set up yet: benchmarks for NFR-PERF-01..04 (RULES.md §4)." && exit 1
