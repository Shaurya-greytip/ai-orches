# Trigger evals

Do plain requests load the right skill? 46 prompts (32 should trigger, 10 should not, 4 confusable) in `trigger_prompts.json`; the answer key is `trigger_expected.json`.

How to run: refresh the descriptions in the prompts file from the skills (`python3 tests/evals/refresh.py`), give **only** `trigger_prompts.json` to a fresh model with the instruction in `refresh.py`'s docstring, save its JSON answer, then `python3 tests/evals/refresh.py --score answer.json`.

Results: 2026-12-13 run 1: 45/46 (fixing-bugs-test-first missed a plain "Fix BUG-17 …"); description widened; run 2: 46/46; the 8 strictly-none prompts all loaded nothing.
2026-12-14 (1.2.0, skills renamed to descriptive names): 46/46, blind judge, first run.
