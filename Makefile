PYTHON ?= python3

.PHONY: setup test eval eval-core eval-semantic eval-live demo check ci

setup:
	git config core.hooksPath .githooks
	chmod +x .githooks/pre-commit

test:
	$(PYTHON) -m unittest discover -s tests -v

eval: eval-core eval-semantic

eval-core:
	$(PYTHON) -m casesentry.evaluate --summary

eval-semantic:
	$(PYTHON) -m casesentry.semantic_eval --summary

eval-live:
	$(PYTHON) -m casesentry.semantic_eval --live --summary

demo:
	$(PYTHON) -m casesentry.web

check: test eval

ci: check
