PYTHON ?= python3

.PHONY: setup test eval eval-core eval-semantic demo check ci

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

demo:
	$(PYTHON) -m casesentry.web

check: test eval

ci: check
