PYTHON ?= python3

.PHONY: setup test eval demo check ci

setup:
	git config core.hooksPath .githooks
	chmod +x .githooks/pre-commit

test:
	$(PYTHON) -m unittest discover -s tests -v

eval:
	$(PYTHON) -m casesentry.evaluate --summary

demo:
	$(PYTHON) -m casesentry.web

check: test eval

ci: check
