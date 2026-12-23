#!/usr/bin/env python3
"""Draw an ERD from feature scripts and service scripts (PostgreSQL). No packages to install.

  python3 sql_erd.py SCRIPTS... --plan              show how the file names are read and the run order
  python3 sql_erd.py SCRIPTS... --out erd           write erd.html, erd.md, erd.svg, erd.png and schema.json

SCRIPTS: .sql files, folders (searched to the bottom) or .zip files, in any order.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import erd_draw                                                    # noqa: E402
import erd_files                                                   # noqa: E402
from erd_draw import table_id                                      # noqa: E402
from erd_links import cardinality, find_links, keys_of                      # noqa: E402
from erd_sql import Schema, scan_uses                              # noqa: E402

FORMATS = ("html", "md", "svg", "png")


# ---------------------------------------------------------------------------- Mermaid / Markdown

def cell(text):
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|").strip()


def mermaid(tables, titles, links, columns=True, compact=()):
    lines = ["```mermaid", "erDiagram"]
    for t in tables:
        name = '"' + titles[t.key].replace('"', "'") + '"'
        if t.missing:
            name += '["' + titles[t.key].replace('"', "'") + ' (not created in this set)"]'
        if not columns or not t.columns:
            lines.append(f"    {name}")
            continue
        lines.append(f"    {name} {{")
        for col in t.columns.values():
            keys = keys_of(t, col.name)
            if t.key in compact and not keys:
                continue
            kind = re.sub(r"\([^)]*,[^)]*\)", "", col.type) or "unknown"
            kind = re.sub(r"[^\w()\[\]-]", "_", kind)
            kind = kind if re.match(r"[A-Za-z_]", kind) else "t_" + kind
            word = re.sub(r"[^\w-]", "_", col.name)
            word = word if re.match(r"[A-Za-z_]", word) else "_" + word
            lines.append(f"        {kind} {word}" + (" " + ", ".join(k for k in keys if k != "ref") if set(keys) - {"ref"} else "")
                         + (' "ref, not a foreign key"' if "ref" in keys else ""))
        lines.append("    }")
    for t, fk in links:
        parent, child = cardinality(t, fk)
        left = {"one": "||", "maybe": "|o"}[parent]
        right = {"many": "o{", "one": "o|"}[child]
        lines.append(f'    "{titles[fk.target.key]}" {left}{"--" if fk.declared else ".."}{right} "{titles[t.key]}" : "{", ".join(fk.cols)}"')
    return "\n".join(lines + ["```"])


def markdown(run):
    out = [f"# {run.title}", "", run.caption + ".", "",
           "A solid line is a foreign key declared in the scripts. A dashed line, marked \"ref\", is a link found from the column name; the database does not enforce it.", ""]
    modules = [m for m in run.modules if any(t.module == m for t in run.tables)]
    if len(modules) > 1:
        out += ["## All modules", "", "Table names only; the columns are in the module diagrams.", "",
                mermaid(run.tables, run.titles, run.links, columns=False), ""]
    for m in modules:
        own = [t for t in run.tables if t.module == m]
        if len(modules) == 1:
            own = list(run.tables)
        keys = {t.key for t in own}
        links = [(t, fk) for t, fk in run.links if t.key in keys or fk.target.key in keys]
        # tables of other modules: only the ones this module points to, or the picture fills up with users
        links = [(t, fk) for t, fk in links if t.key in keys]
        near = []
        for t, fk in links:
            if fk.target.key not in keys and fk.target not in near:
                near.append(fk.target)
        out += [f"## {pretty(m)}", ""]
        if near:
            out += ["From other modules (keys only): " + ", ".join(f"`{run.titles[t.key]}`" for t in near), ""]
        out += [mermaid(own + near, run.titles, links, compact={t.key for t in near}), ""]
        for t in own:
            if t.comment:
                out.append(f"- `{run.titles[t.key]}`: {cell(t.comment)}")
        if any(t.comment for t in own):
            out.append("")
    if run.links:
        out += ["## Links", "", "| From | To | Declared? | On delete |", "| --- | --- | --- | --- |"]
        for t, fk in run.links:
            how = "yes" if fk.declared else "no: " + fk.reason
            out.append(f"| `{run.titles[t.key]}.{', '.join(fk.cols)}` | `{run.titles[fk.target.key]}.{', '.join(fk.ref_cols) or '?'}` | {how} | {fk.on_delete or ''} |")
        out.append("")
    changes = [(h, t) for s in run.order for t in run.tables for h in t.history
               if h["file"] == s.name and h["kind"] == "service"]
    if changes:
        out += ["## What the service scripts changed", "", "| Script | Table | Change |", "| --- | --- | --- |"]
        out += [f"| `{cell(h['file'])}` | `{run.titles[t.key]}` | {cell(h['text'])} |" for h, t in changes]
        out.append("")
    checks = run.checks()
    if checks:
        out += ["## To check", ""] + [f"- {cell(c)}" for c in checks] + [""]
    out += ["## Scripts, in the order they were applied", "", "| # | Script | Module | Kind |", "| --- | --- | --- | --- |"]
    out += [f"| {i} | `{cell(s.path)}` | {cell(s.module)} | {s.kind} |" for i, s in enumerate(run.order, 1)]
    return "\n".join(out) + "\n"


def pretty(module):
    label = (module or "Outside this set").replace("_", " ")
    return label[:1].upper() + label[1:]


# ---------------------------------------------------------------------------- PNG

def browsers():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge"):
        if shutil.which(name):
            yield shutil.which(name)
    places = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]
    for root in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)")):
        if root:
            places += [os.path.join(root, "Google/Chrome/Application/chrome.exe"), os.path.join(root, "Microsoft/Edge/Application/msedge.exe")]
    for p in places:
        for hit in glob.glob(p):
            yield hit


def write_png(svg_path, png_path):
    """Uses whatever is on the machine. Returns False when nothing can do it."""
    with open(svg_path, encoding="utf-8") as fh:
        svg = fh.read()
    w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
    scale = max(0.25, min(2.0, 14000 / max(w, h)))
    if os.path.exists(png_path):
        os.remove(png_path)

    def ran(cmd):
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90, check=True)
        except (OSError, subprocess.SubprocessError):
            pass
        return os.path.isfile(png_path) and os.path.getsize(png_path) > 500
    if shutil.which("rsvg-convert") and ran(["rsvg-convert", "--unlimited", "-z", str(scale), "-o", png_path, svg_path]):
        return True
    for browser in browsers():
        with tempfile.TemporaryDirectory() as tmp:
            page = os.path.join(tmp, "erd.html")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(f'<!DOCTYPE html><meta charset="utf-8"><style>body{{margin:0}}svg{{display:block}}</style>{svg}')
            cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={os.path.join(tmp, 'p')}",
                   f"--force-device-scale-factor={scale}", f"--window-size={w},{h}", f"--screenshot={os.path.abspath(png_path)}"]
            if hasattr(os, "geteuid") and os.geteuid() == 0:
                cmd.append("--no-sandbox")                          # Chrome refuses to start as root without it
            if ran(cmd + ["file://" + page.replace(os.sep, "/")]):
                return True
    if shutil.which("inkscape") and ran(["inkscape", svg_path, "-o", png_path, "-d", str(96 * scale)]):
        return True
    return False


# ---------------------------------------------------------------------------- the run

class Run:
    def __init__(self, args, order, skipped):
        self.args, self.order, self.skipped = args, order, skipped
        self.schema = Schema()
        for s in order:
            self.schema.run(s)
        self.schema.finish()
        for t in self.schema.tables.values():
            if t.missing:
                t.module = ""
        self.found = find_links(self.schema, args.link, args.unlink, guess=not args.no_guess)
        every = list(self.schema.tables.values())
        schemas = {t.key[0] for t in every}
        same = {t.name for t in every if sum(o.name == t.name for o in every) > 1}
        self.titles = {t.key: (table_id(t) if len(schemas - {""}) > 1 or t.name in same else t.name) for t in every}
        self.modules = list(dict.fromkeys(s.module for s in order)) + [""]
        self.tables, self.compact, shown = every, set(), every
        if args.modules:
            want = set(args.modules)
            own = {t.key for t in every if t.module in want}
            near = {fk.target.key for t in every if t.key in own for fk in t.fks} | \
                   {t.key for t in every for fk in t.fks if fk.target.key in own}
            self.compact = near - own
            shown = [t for t in every if t.key in own | near]
            for t in shown:
                if t.key in self.compact:
                    t.fks = [fk for fk in t.fks if fk.target.key in own]
        shown.sort(key=lambda t: self.modules.index(t.module) if t.module in self.modules else 99)
        self.tables = shown
        self.links = [(t, fk) for t in shown for fk in t.fks]
        for t, fk in self.links:
            fk.target.referenced = getattr(fk.target, "referenced", set()) | set(fk.ref_cols)
        self.title = args.title or ("ERD: " + ", ".join(pretty(m) for m in args.modules) if args.modules else "Entity relationship diagram")
        real = [t for t in shown if not t.missing]
        mods = len({t.module for t in real})
        guessed = sum(not fk.declared for _, fk in self.links)
        self.counts = {"scripts": len(order), "tables": len(real), "modules": mods, "missing": len(shown) - len(real),
                       "declared": len(self.links) - guessed, "guessed": guessed}
        features = sum(s.kind == "feature" for s in order)
        plural = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
        self.caption = (f"{plural(len(real), 'table')} in {plural(mods, 'module')}, after {plural(features, 'feature script')} and "
                        f"{plural(len(order) - features, 'service script')}")

    def hubs(self):
        count = {}
        for t, fk in self.links:
            if fk.target is not t:
                count.setdefault(fk.target.name, set()).add(t.key)
        return [(n, len(v)) for n, v in count.items() if len(v) >= 10 and len(v) > 0.4 * len(self.tables)]

    def checks(self):
        """Everything a person should look at, in plain sentences. With --modules, only what is about them."""
        out, want = [], set(self.args.modules)
        home = {s.name: s.module for s in self.order}
        about = {t.name for t in self.tables if t.key not in self.compact}
        for n in self.schema.notes:
            if n["level"] == "warn" and (not want or home.get(n["file"]) in want):
                where = n["file"] + (f" line {n['line']}" if n["line"] else "")
                out.append(f"{where}: {n['text']}" if where else n["text"])
        for a in (a for a in self.found["ambiguous"] if a["table"] in about):
            out.append(f"{a['table']}.{a['column']} could point to {' or '.join(a['options'])}; not drawn")
        for u in (u for u in self.found["unmatched"] if u["table"] in about):
            out.append(f"{u['table']}.{u['column']} looks like a link, but {u['reason'] or 'no table fits its name'}; not drawn")
        people = [p for p in self.found["people"] if p.rsplit(".", 1)[0] in about]
        if people:
            out.append(f"{', '.join(people)}: may hold the id of a person, but the scripts do not say from which table; not drawn")
        for p in self.found["problems"]:
            out.append(f"--link / --unlink {p}: no such table or column")
        for s in (s for s in self.order if not want or s.module in want):
            for d in s.doubts:
                out.append(f"{s.name}: {d}" + ("" if d.startswith("by number") else f"; read as module '{s.module}', {s.kind}"))
        for s in (s for s in self.skipped if not want or s.module in want):
            out.append(f"{s.name}: left out, because its name says it undoes changes")
        return out

    def data(self):
        tables = []
        for t in self.tables:
            tables.append({
                "id": table_id(t), "title": self.titles[t.key], "module": t.module, "comment": t.comment, "missing": t.missing,
                "columnsKnown": t.known_columns, "partitions": t.partitions, "origin": t.origin,
                "columns": [{"name": c.name, "type": c.type, "required": not c.nullable, "default": c.default, "comment": c.comment,
                             "keys": keys_of(t, c.name),
                             "values": c.enum, "generated": c.generated, "identity": c.identity,
                             "script": c.origin, "changedByService": c.by_service} for c in t.columns.values()],
                "unique": [k.cols for k in t.uniques if len(k.cols) > 1],
                "links": [{"columns": fk.cols, "to": table_id(fk.target), "toColumns": fk.ref_cols, "declared": fk.declared,
                           "onDelete": fk.on_delete, "reason": fk.reason, "parent": cardinality(t, fk)[0], "child": cardinality(t, fk)[1]} for fk in t.fks],
                "history": t.history})
        return {"title": self.title, "caption": self.caption, "counts": self.counts, "modules": self.modules,
                "scripts": [s.as_dict() for s in self.order], "leftOut": [s.path for s in self.skipped],
                "checks": self.checks(), "tables": tables}


def write_all(run, out, formats):
    os.makedirs(out, exist_ok=True)
    made, failed = [], []

    def save(name, text):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        made.append(name)
    data = run.data()
    save("schema.json", json.dumps(data, indent=1, ensure_ascii=False))
    if "md" in formats:
        save("erd.md", markdown(run))
    if {"svg", "png", "html"} & set(formats) and run.tables:
        draw = lambda mode: erd_draw.Picture(run.tables, run.modules, mode, run.titles, set(run.args.collapse), run.compact)
        want = run.args.columns
        if want == "auto":
            want = "keys" if len(run.tables) > 40 else "all"
        main = draw(want)
        if {"svg", "png"} & set(formats):
            svg = erd_draw.standalone(main, run.title, run.caption + (" · keys only" if want == "keys" else ""))
            save("erd.svg", svg)
            if "png" in formats:
                if write_png(os.path.join(out, "erd.svg"), os.path.join(out, "erd.png")):
                    made.append("erd.png")
                else:
                    failed.append("erd.png (no browser or converter could be used; the page has a Download PNG button)")
            if "svg" not in formats:
                os.remove(os.path.join(out, "erd.svg"))
                made.remove("erd.svg")
        if "html" in formats:
            other = draw("keys" if want == "all" else "all")
            views = {want: main, ("keys" if want == "all" else "all"): other}
            with open(os.path.join(HERE, "..", "assets", "viewer.html"), encoding="utf-8") as fh:
                page = fh.read()
            page_data = dict(data, view=want, sizes={m: [round(p.w), round(p.h)] for m, p in views.items()},
                             areas={m: {k: [round(v) for v in a] for k, a in p.areas.items()} for m, p in views.items()})
            fill = {"TITLE": erd_draw.escape(run.title), "CAPTION": erd_draw.escape(run.caption),
                    "VIEW_ALL": views["all"].body(), "VIEW_KEYS": views["keys"].body(), "LIGHT_CSS": json.dumps(erd_draw.light_css()),
                    "DATA": json.dumps(page_data, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", " ").replace("\u2029", " ")}
            save("erd.html", re.sub(r"\[\[(\w+)\]\]", lambda m: fill.get(m.group(1), m.group(0)), page))
    return made, failed


def show_plan(order, skipped):
    print(f"Run order ({len(order)} scripts)")
    width = max([len(s.path) for s in order] or [0])
    for i, s in enumerate(order, 1):
        seq = ".".join(map(str, s.seq)) or "-"
        print(f"  {i:>3}. {s.path:<{width}}  module={s.module}  kind={s.kind}  sequence={seq}")
    for s in skipped:
        print(f"  left out: {s.path} (its name says it undoes changes)")
    doubts = [(s, d) for s in order for d in s.doubts]
    if doubts:
        print("\nConfirm with the person")
        for s, d in doubts:
            print(f"  {s.name}: {d}" + ("" if d.startswith("by number") else f" -> module={s.module}, kind={s.kind}"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scripts", nargs="+", help=".sql files, folders or .zip files")
    p.add_argument("--out", default="erd", help="output folder (default: erd)")
    p.add_argument("--plan", action="store_true", help="only show how the names are read and the run order")
    p.add_argument("--config", help="JSON file with any of: pattern, order, link, unlink, collapse, title")
    p.add_argument("--pattern", help="regex for the path, with groups (?P<module>) (?P<kind>) (?P<seq>)")
    p.add_argument("--order", help="text file with one script name per line, in run order; scripts not listed are left out")
    p.add_argument("--link", action="append", default=[], metavar="CHILD.COL=PARENT.COL", help="draw this link (repeat for more)")
    p.add_argument("--unlink", action="append", default=[], metavar="CHILD.COL", help="do not guess a link for this column (repeat for more)")
    p.add_argument("--no-guess", action="store_true", help="draw declared foreign keys only")
    p.add_argument("--modules", type=lambda v: [m.strip().lower() for m in v.split(",") if m.strip()], default=[], help="only these modules, plus the tables next to them")
    p.add_argument("--collapse", type=lambda v: [m.strip() for m in v.split(",") if m.strip()], default=[], help="tables whose links are not drawn as lines, such as tenant")
    p.add_argument("--columns", choices=("auto", "all", "keys"), default="auto", help="columns in the SVG and PNG (auto: keys only above 40 tables)")
    p.add_argument("--formats", type=lambda v: [f.strip() for f in v.split(",")], default=list(FORMATS), help="any of html,md,svg,png")
    p.add_argument("--title")
    args = p.parse_args(argv)
    bad = [f for f in args.formats if f not in FORMATS]
    if bad:
        p.error(f"unknown format: {', '.join(bad)}")
    listed = None
    if args.config:
        with open(args.config, encoding="utf-8") as fh:
            conf = json.load(fh)
        args.pattern, args.title = args.pattern or conf.get("pattern"), args.title or conf.get("title")
        args.link, args.unlink = conf.get("link", []) + args.link, conf.get("unlink", []) + args.unlink
        args.collapse += conf.get("collapse", [])
        listed = conf.get("order")
    if args.order:
        with open(args.order, encoding="utf-8") as fh:
            listed = fh.read().splitlines()

    scripts, missing = erd_files.collect(args.scripts)
    for m in missing:
        print(f"Not found: {m}", file=sys.stderr)
    if not scripts:
        print("No .sql files found.", file=sys.stderr)
        return 1
    erd_files.classify(scripts, args.pattern)
    skipped = []
    if listed:
        order, unknown = erd_files.apply_manual_order(scripts, listed)
        for n in unknown:
            print(f"In the order list but not in the set: {n}", file=sys.stderr)
        rest = [s.name for s in scripts if s not in order]
        if rest:
            print(f"Not in the order list, so left out: {', '.join(rest)}", file=sys.stderr)
    else:
        skipped = [s for s in scripts if s.kind == "rollback"]
        for s in scripts:
            scan_uses(s)
        order = erd_files.order(scripts)
    if args.plan:
        show_plan(order, skipped)
        return 0
    if args.modules:
        known = {s.module for s in order}
        wrong = [m for m in args.modules if m not in known]
        if wrong:
            print(f"No such module: {', '.join(wrong)}. Modules: {', '.join(sorted(known))}", file=sys.stderr)
            return 1
    run = Run(args, order, skipped)
    if not run.tables:
        print("The scripts create no tables, so there is nothing to draw.", file=sys.stderr)
        return 1
    made, failed = write_all(run, args.out, args.formats)
    c = run.counts
    print(f"{run.caption}.")
    print(f"Links: {c['declared']} declared, {c['guessed']} found from column names." + (f" {c['missing']} tables are used but not created in this set." if c["missing"] else ""))
    print(f"Written to {args.out}: {', '.join(made)}")
    for f in failed:
        print(f"Not written: {f}")
    guessed = [(t, fk) for t, fk in run.links if not fk.declared]
    if guessed:
        print("\nLinks found from column names")
        for t, fk in guessed:
            print(f"  {run.titles[t.key]}.{fk.cols[0]} -> {run.titles[fk.target.key]}.{fk.ref_cols[0]}  ({fk.reason})")
    checks = run.checks()
    if checks:
        print(f"\nTo check ({len(checks)})")
        for line in checks:
            print(f"  - {line}")
    for name, n in run.hubs():
        if name not in args.collapse:
            print(f"\nTip: {n} tables point to {name}. Use --collapse {name} for a clearer picture.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:                                # output piped to head
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
