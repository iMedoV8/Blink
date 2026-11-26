# Local gate (RULES.md §5). CI runs the same targets (.github/workflows/checks.yml).
# PY is the Python that has python_app/requirements-dev.txt installed (your .venv).
PY ?= python3
RSCRIPT ?= Rscript

.PHONY: check check-python check-r docs-check docs security perf

check: check-python check-r docs-check

check-python:
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .
	$(PY) -m pytest

check-r:
	$(RSCRIPT) r/blinkstats/tests/run_tests.R
	@if [ -d r/shiny/tests/testthat ]; then \
		$(RSCRIPT) -e 'testthat::test_dir("r/shiny/tests/testthat", stop_on_failure = TRUE)'; \
	else echo "check-r: no Shiny tests yet (r/shiny/tests/testthat)"; fi

# Documentation consistency: links and anchors, traceability, index (standard library only).
docs-check:
	$(PY) tools/docs_check.py

# Word documentation pack: renders every Mermaid diagram (needs pandoc and Node.js/npx).
docs:
	bash docs/build/build_pack.sh

security:
	gitleaks git --no-banner --redact .

perf:
	@echo "Not set up yet: the speed benchmark for SPEED-FPS and SPEED-ALERT (docs/guide/vision-lead.md)." && exit 1
