"""Trigger eval helper.

Blind-judge instruction (give the judge ONLY trigger_prompts.json):
  For each prompt, as a Cursor agent would, load at most ONE skill whose description says it should be used for
  this message, or "none" if no description clearly fits. Reply with only a JSON object {"<id>": "<skill or none>"}.

Usage: python3 tests/evals/refresh.py            # copy current descriptions into trigger_prompts.json
       python3 tests/evals/refresh.py --score answer.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "..", "..", "skills")
PROMPTS = os.path.join(HERE, "trigger_prompts.json")
EXPECTED = os.path.join(HERE, "trigger_expected.json")

if len(sys.argv) > 2 and sys.argv[1] == "--score":
    exp, got = json.load(open(EXPECTED)), json.load(open(sys.argv[2]))
    prompts = {str(p["id"]): p["prompt"] for p in json.load(open(PROMPTS))["prompts"]}
    misses = [(k, got.get(k), a) for k, a in exp.items() if got.get(k) not in a]
    print(f"{len(exp) - len(misses)}/{len(exp)} correct")
    for k, g, a in misses:
        print(f"#{k}: got {g}, expected {a} — {prompts[k]}")
    sys.exit(1 if misses else 0)

data = json.load(open(PROMPTS))
skills = []
for d in sorted(os.listdir(SKILLS)):
    f = os.path.join(SKILLS, d, "SKILL.md")
    if os.path.isfile(f):
        t = open(f).read()
        if not re.search(r"^disable-model-invocation: true", t, re.M):
            skills.append({"name": d, "description": re.search(r"^description:\s*(.*)$", t, re.M).group(1)})
data["skills"] = skills
json.dump(data, open(PROMPTS, "w"), indent=1)
print(f"{len(skills)} skills refreshed")
