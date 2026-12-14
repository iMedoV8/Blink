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

CAMERA ?= auto
perf:
	$(PY) -m python_app.bench --seconds 30 --camera-device "$(CAMERA)"

DB ?= data/blink.sqlite
OUT ?= data/brief_export.csv
.PHONY: export
export:
	$(PY) -m python_app.storage.export --db "$(DB)" --out "$(OUT)"

# Run on seeded, labelled simulation data only, in a separate ignored directory.
DEMO_DIR ?= data/demo
.PHONY: demo demo-data
demo: demo-data

demo-data:
	$(RSCRIPT) r/blinkstats/inst/scripts/make_demo_data.R --dir="$(DEMO_DIR)" --reuse=true
	$(RSCRIPT) r/blinkstats/inst/scripts/make_params_v1.R --db="$(DEMO_DIR)/study.sqlite" --outside="$(DEMO_DIR)/dmd.csv" --out-dir="$(DEMO_DIR)" --params-out="$(DEMO_DIR)/params_v1_simulated.json"
	$(RSCRIPT) r/blinkstats/inst/scripts/make_results.R --db="$(DEMO_DIR)/study.sqlite" --params="$(DEMO_DIR)/params_v1_simulated.json" --uta="$(DEMO_DIR)/uta.csv" --out-dir="$(DEMO_DIR)"

# The final report as a PDF (needs Quarto and R). Uses the simulated study until the real one has run.
REPORT_DIR ?= data/report
REPORT_OUT ?= Blink-Final-Report.pdf
.PHONY: report
report:
	test -f "$(REPORT_DIR)/sim/study.sqlite" || $(MAKE) demo-data DEMO_DIR="$(REPORT_DIR)/sim"
	quarto render r/quarto/paper.qmd --output "$(REPORT_OUT)" \
		$(if $(wildcard $(REPORT_DIR)/team.yml),--metadata-file "$(CURDIR)/$(REPORT_DIR)/team.yml") \
		-P db:"$(CURDIR)/$(REPORT_DIR)/sim/study.sqlite" \
		-P outside_train:"$(CURDIR)/$(REPORT_DIR)/sim/dmd.csv" \
		-P outside_test:"$(CURDIR)/$(REPORT_DIR)/sim/uta.csv" \
		-P clips:"$(CURDIR)/$(REPORT_DIR)/clips_results.rds" \
		-P demo_db:"$(CURDIR)/$(REPORT_DIR)/demo.sqlite"
