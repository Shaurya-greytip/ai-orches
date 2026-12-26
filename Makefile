# Self-tests for DevFlow. Needs python3 + pytest; shellcheck is used when present.
.PHONY: test lint check install-dry-run test-sample

test: lint
	python3 -m pytest -q tests

lint:
	@bash -n install.sh
	@if command -v shellcheck >/dev/null; then shellcheck -S warning install.sh; else echo "shellcheck not installed: skipped"; fi
	@python3 -m py_compile $$(find skills evals -name '*.py')
	@find . -name __pycache__ -prune -exec rm -rf {} +

install-dry-run:
	CURSOR_HOME=$$(mktemp -d)/.cursor ./install.sh --dry-run

# Builds the sample with Gradle and finds the planted mistakes. Needs Java 21, and the network the first time.
test-sample:
	DEVFLOW_GRADLE=1 python3 -m pytest -q tests/test_sample.py

check: test install-dry-run
