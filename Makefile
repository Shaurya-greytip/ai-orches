# Self-tests for the ai-orchestrator set. Needs python3 + pytest; shellcheck is used when present.
.PHONY: test lint check install-dry-run

test: lint
	python3 -m pytest -q tests

lint:
	@bash -n install.sh
	@if command -v shellcheck >/dev/null; then shellcheck -S warning install.sh; else echo "shellcheck not installed: skipped"; fi
	@python3 -m py_compile skills/_shared/scripts/orch_check.py skills/test-driven-ticket/scripts/tdd_check.py \
		skills/setting-up-a-repo/scripts/orch_doctor.py skills/capturing-learnings/scripts/learning_check.py \
		skills/what-to-do/scripts/what_to_do.py
	@find . -name __pycache__ -prune -exec rm -rf {} +

install-dry-run:
	CURSOR_HOME=$$(mktemp -d)/.cursor ./install.sh --dry-run

check: test install-dry-run
