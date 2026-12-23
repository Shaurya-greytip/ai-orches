"""Stack packs: every pack is complete and linked, agents point at it, and no file a Java team
reads carries another language's examples."""
import glob
import os
import re

import pytest

from conftest import SET, SKILLS

STACKS = os.path.join(SKILLS, "_shared", "stacks")
PACKS = sorted(d for d in os.listdir(STACKS) if os.path.isdir(os.path.join(STACKS, d)))
REFERENCE_PACK = "java"
AGENTS = ["orch-implementer", "orch-verifier", "orch-analyst", "orch-curator"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def pack_files(pack):
    return sorted(f for f in os.listdir(os.path.join(STACKS, pack)) if f.endswith(".md"))


def test_java_pack_exists():
    assert REFERENCE_PACK in PACKS


@pytest.mark.parametrize("pack", PACKS)
def test_pack_has_the_same_files_as_the_reference(pack):
    assert pack_files(pack) == pack_files(REFERENCE_PACK)


@pytest.mark.parametrize("pack", PACKS)
def test_pack_readme_links_every_file(pack):
    readme = read(os.path.join(STACKS, pack, "README.md"))
    linked = set(re.findall(r"\]\(([\w-]+\.md)\)", readme))
    assert linked == set(pack_files(pack)) - {"README.md"}


@pytest.mark.parametrize("pack", PACKS)
def test_pack_listed_in_stacks_readme(pack):
    assert f"[{pack}/](" in read(os.path.join(STACKS, "README.md"))


@pytest.mark.parametrize("path", sorted(glob.glob(os.path.join(STACKS, "*", "*.md"))))
def test_pack_files_stay_small(path):
    n = len(read(path).splitlines())
    assert n <= 160, f"{os.path.relpath(path, SET)} has {n} lines; keep a pack file under ~150"


def test_java_pack_code_is_java_only():
    allowed = {"java", "text", "yaml", "bash", "sql", "groovy", "kotlin", "xml", ""}
    bad = []
    for path in glob.glob(os.path.join(STACKS, "java", "*.md")):
        for lang in re.findall(r"^```(\w*)", read(path), flags=re.M):
            if lang not in allowed:
                bad.append(f"{os.path.basename(path)}: ```{lang}")
    assert not bad, bad


@pytest.mark.parametrize("a", AGENTS)
def test_agents_read_the_stack_pack(a):
    text = read(os.path.join(SET, "agents", f"{a}.md"))
    assert "_shared/stacks/<stack>/" in text and "`Stack:`" in text


def test_agents_md_template_has_stack_line():
    text = read(os.path.join(SKILLS, "setting-up-a-repo", "templates", "AGENTS.section.md"))
    assert re.search(r"^- Stack: <TODO: java \| other> · Spring Boot:", text, flags=re.M)


# Words and fences that mean another language's tooling or examples.
OTHER_LANGS = re.compile(
    r"\b(npm|npx|yarn|pnpm|jest|vitest|mocha|tsconfig|node_modules|package\.json|pytest|pip install|"
    r"go test|go\.mod|cargo|rspec|console\.log)\b|^```(js|jsx|ts|tsx|javascript|typescript|python|py|go|rust|ruby)\b",
    flags=re.M | re.I)


def java_facing_files():
    files = glob.glob(os.path.join(SKILLS, "**", "*.md"), recursive=True)
    files += glob.glob(os.path.join(SKILLS, "**", "*.mdc"), recursive=True)
    files += glob.glob(os.path.join(SET, "agents", "*.md"))
    return sorted(files)


def test_no_other_language_examples_in_skills_rules_or_agents():
    hits = []
    for path in java_facing_files():
        for m in OTHER_LANGS.finditer(read(path)):
            hits.append(f"{os.path.relpath(path, SET)}: {m.group(0)}")
    assert not hits, hits
