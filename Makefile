PYTHON ?= python3

.PHONY: setup test eval check ci

setup:
	git config core.hooksPath .githooks
	chmod +x .githooks/pre-commit

test:
	$(PYTHON) -m unittest discover -s tests -v

eval:
	$(PYTHON) -m casesentry.evaluate --summary

check: test eval

ci: check
