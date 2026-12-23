"""Lay the tables out by module, route the links around the tables, and write SVG."""
import bisect
import heapq
import math
from html import escape

from erd_links import cardinality, keys_of

HEAD, ROW, FOOT = 32, 21, 20
GUTTER, GAP, PAD, TITLE, BETWEEN = 100, 40, 48, 34, 60
TRACKS = (20, 30, 40, 50)
SIDE = 18                          # room for the crow's foot: no other link runs here
PALETTE = 8
AUDIT = {"created_by", "updated_by", "modified_by", "deleted_by", "created_at", "updated_at", "created_on", "updated_on"}

# Arial / Helvetica advance widths, enough to size a box without a font library
WIDE = {**dict.fromkeys("iljI.,:;'|!", .25), **dict.fromkeys("frt()[] -", .33), **dict.fromkeys("mwMW", .84),
        **dict.fromkeys("ABCDEFGHJKLNOPQRSTUVXYZ", .69), "_": .556}


def text_width(text, size):
    return sum(WIDE.get(c, .556 if ord(c) < 0x2e80 else 1) for c in text) * size * 1.04


class Box:
    def __init__(self, table, title, rows, hidden, note):
        self.table, self.title, self.rows, self.hidden, self.note = table, title, rows, hidden, note
        names = max([text_width(r["name"], 12) for r in rows] or [0])
        types = max([text_width(r["type"], 11) for r in rows] or [0])
        self.indent = 54 if any("PK" in r["keys"] and {"FK", "ref"} & set(r["keys"]) for r in rows) else 36
        self.w = max(170, self.indent + 4 + names + 22 + types + 20, text_width(title, 13) * 1.08 + 28, text_width(note, 11) + 24)
        self.h = HEAD + ROW * len(rows) + (FOOT if note else 0) + 6
        self.x = self.y = 0

    def row_y(self, column):
        for i, r in enumerate(self.rows):
            if r["name"] == column:
                return self.y + HEAD + ROW * i + ROW / 2 + 3
        return self.y + HEAD / 2


def table_id(table):
    return ".".join(p for p in table.key if p)


def short_type(col):
    t = col.type
    return t if len(t) <= 24 else t[:23] + "…"


def make_box(table, mode, title):
    referenced = getattr(table, "referenced", set())
    rows = []
    for col in table.columns.values():
        keys = keys_of(table, col.name)
        if mode == "keys" and not keys and col.name not in referenced:
            continue
        rows.append({"name": col.name, "type": short_type(col), "keys": keys, "service": col.by_service,
                     "nullable": col.nullable})
    hidden = len(table.columns) - len(rows)
    note = ""
    if table.missing:
        note = "not created in this set"
    elif not table.known_columns:
        note = "columns not known"
    elif hidden:
        note = f"+ {hidden} more column{'s' if hidden > 1 else ''}"
    elif table.partitions:
        note = f"{table.partitions} partition{'s' if table.partitions > 1 else ''}"
    return Box(table, title, rows, hidden, note)


# ---------------------------------------------------------------------------- layout

def ranks(nodes, edges):
    """Longest path from the parents; edges is a list of (parent, child). Cycles are cut."""
    children = {n: [] for n in nodes}
    for p, c in edges:
        if c not in children[p]:
            children[p].append(c)
    state, kept, topo = {}, [], []
    for root in sorted(nodes, key=lambda n: (sum(n == c for _, c in edges), -len(children[n]), n)):
        if root in state:
            continue
        state[root] = 1
        stack = [(root, iter(children[root]))]
        while stack:
            n, it = stack[-1]
            for c in it:
                if state.get(c) == 1:
                    continue
                kept.append((n, c))
                if c not in state:
                    state[c] = 1
                    stack.append((c, iter(children[c])))
                    break
            else:
                state[n] = 2
                topo.append(n)
                stack.pop()
    rank = {n: 0 for n in nodes}
    down = {n: [] for n in nodes}
    for p, c in kept:
        down[p].append(c)
    for n in reversed(topo):
        for c in down[n]:
            rank[c] = max(rank[c], rank[n] + 1)
    has_parent = {c for _, c in kept}
    for n in nodes:
        if n not in has_parent and down[n]:
            rank[n] = min(rank[c] for c in down[n]) - 1
    return rank


def layout_module(boxes, edges):
    """Place boxes from (0,0). Returns width, height."""
    ids = list(boxes)
    edges = [(p, c) for p, c in edges if p != c]
    linked = {n for e in edges for n in e}
    rank = ranks([n for n in ids if n in linked], edges) if linked else {}
    area = sum((b.w + GUTTER) * (b.h + GAP) for b in boxes.values())
    limit = max(max(b.h for b in boxes.values()), 0.85 * math.sqrt(area))
    near = {n: [] for n in ids}
    for p, c in edges:
        near[p].append(c)
        near[c].append(p)
    columns = []

    def fill(names):
        """One rank, split into more columns when it is too tall."""
        total = sum(boxes[n].h + GAP for n in names) - GAP
        parts = max(1, math.ceil(total / (limit * 1.15)))
        goal, col, used = total / parts, [], 0
        for n in names:
            if col and used + boxes[n].h / 2 > goal and len(columns) >= 0:
                columns.append(col)
                col, used = [], 0
            col.append(n)
            used += boxes[n].h + GAP
        if col:
            columns.append(col)

    place = {}
    for r in range(max(rank.values(), default=-1) + 1):
        names = [n for n in rank if rank[n] == r]
        names.sort(key=lambda n: (sum(place.get(m, 0) for m in near[n] if m in place) / max(1, sum(m in place for m in near[n])), -len(near[n]), n))
        for i, n in enumerate(names):
            place[n] = i * 1.0 / max(1, len(names) - 1) if len(names) > 1 else .5
        fill(names)
    alone = sorted((n for n in ids if n not in linked), key=lambda n: (-boxes[n].h, n))
    if alone:
        fill(alone)
    # order inside columns by the middle of the neighbours
    def stack(col, x):
        y = 0
        for n in col:
            boxes[n].x, boxes[n].y = x, y
            y += boxes[n].h + GAP

    def spread():
        x = 0
        for col in columns:
            w = max(boxes[n].w for n in col)
            stack(col, x)
            for n in col:
                boxes[n].w = w
            x += w + GUTTER
        return x - GUTTER
    width = spread()
    for sweep in range(8):
        for col in (columns if sweep % 2 == 0 else columns[::-1]):
            def middle(n):
                ys = [boxes[m].y + boxes[m].h / 2 for m in near[n] if m not in col]
                return sum(ys) / len(ys) if ys else boxes[n].y + boxes[n].h / 2
            want = {n: middle(n) for n in col}
            col.sort(key=lambda n: want[n])
            stack(col, boxes[col[0]].x)
            pulls = [want[n] - boxes[n].y - boxes[n].h / 2 for n in col if near[n]]
            shift = sum(pulls) / len(pulls) if pulls else 0
            for n in col:
                boxes[n].y += shift
    tops = [min(boxes[n].y for n in col) for col in columns]
    if alone:                                             # unlinked tables line up with the top
        for col in columns:
            if col[0] in alone:
                low = min(t for t, c in zip(tops, columns) if c[0] not in alone) if linked else 0
                stack(col, boxes[col[0]].x)
                for n in col:
                    boxes[n].y += low
    low = min(b.y for b in boxes.values())
    for b in boxes.values():
        b.y -= low
    return width, max(b.y + b.h for b in boxes.values())


def pack(areas, links):
    """areas: module -> (w, h). links: (a, b) -> count. Returns module -> (x, y)."""
    weight = {m: sum(n for pair, n in links.items() if m in pair) for m in areas}
    left = sorted(areas, key=lambda m: (-weight[m], -areas[m][0] * areas[m][1], m))
    spots = {}
    while left:
        if not spots:
            m = left.pop(0)
            spots[m] = (0, 0)
            continue
        m = max(left, key=lambda k: (sum(links.get((k, p), 0) + links.get((p, k), 0) for p in spots), areas[k][0] * areas[k][1]))
        left.remove(m)
        w, h = areas[m]
        best = None
        xs = {x for x, _ in spots.values()} | {spots[p][0] + areas[p][0] + BETWEEN for p in spots}
        ys = {y for _, y in spots.values()} | {spots[p][1] + areas[p][1] + BETWEEN for p in spots}
        for x in xs:
            for y in ys:
                if any(x < spots[p][0] + areas[p][0] + BETWEEN and spots[p][0] < x + w + BETWEEN and
                       y < spots[p][1] + areas[p][1] + BETWEEN and spots[p][1] < y + h + BETWEEN for p in spots):
                    continue
                right = max([x + w] + [spots[p][0] + areas[p][0] for p in spots])
                down = max([y + h] + [spots[p][1] + areas[p][1] for p in spots])
                size = max(right, down * 1.7)
                pull = sum((links.get((m, p), 0) + links.get((p, m), 0)) *
                           (abs(x + w / 2 - spots[p][0] - areas[p][0] / 2) + abs(y + h / 2 - spots[p][1] - areas[p][1] / 2))
                           for p in spots)
                cost = size * 3 + pull / max(1, weight[m]) + (x + y) * .01
                if best is None or cost < best[0]:
                    best = (cost, x, y)
        spots[m] = best[1:]
    return spots


# ---------------------------------------------------------------------------- routing

class Router:
    def __init__(self, boxes, bounds):
        self.boxes = boxes
        self.xs = self.lines([v for b in boxes for t in TRACKS for v in (b.x - t, b.x + b.w + t)] + [bounds[0], bounds[2]],
                             always=[v for b in boxes for v in (b.x - TRACKS[0], b.x + b.w + TRACKS[0])])
        self.gaps = self.lines([v for b in boxes for t in (14, 26) for v in (b.y - t, b.y + b.h + t)] + [bounds[1], bounds[3]])
        self.used_h, self.used_v = {}, {}
        self.walls_v = [self.merge([(b.y - 8, b.y + b.h + 8) for b in boxes if b.x - SIDE < x < b.x + b.w + SIDE]) for x in self.xs]
        self.walls_h = {}

    @staticmethod
    def lines(values, always=()):
        out = sorted({round(v, 1) for v in always})
        for v in sorted({round(v, 1) for v in values}):
            i = bisect.bisect_left(out, v)
            if (i == 0 or v - out[i - 1] >= 6) and (i == len(out) or out[i] - v >= 6):
                out.insert(i, v)
        return out

    @staticmethod
    def merge(spans):
        out = []
        for a, b in sorted(spans):
            if out and a <= out[-1][1]:
                out[-1] = (out[-1][0], max(b, out[-1][1]))
            else:
                out.append((a, b))
        return out

    @staticmethod
    def hits(walls, a, b):
        i = bisect.bisect_left(walls, (b, -1e9))
        return i > 0 and walls[i - 1][1] > a

    def wall_h(self, y):
        if y not in self.walls_h:
            self.walls_h[y] = self.merge([(b.x - SIDE, b.x + b.w + SIDE) for b in self.boxes if b.y - 8 < y < b.y + b.h + 8])
        return self.walls_h[y]

    @staticmethod
    def crowd(spans, a, b, group):
        cost = 0
        for s, e, g in spans:
            if g != group and s < b and a < e:
                cost += 60 + 2 * (min(b, e) - max(a, s))
        return cost

    def near_x(self, x):
        i = bisect.bisect_left(self.xs, x)
        return min((j for j in (i - 1, i) if 0 <= j < len(self.xs)), key=lambda j: abs(self.xs[j] - x))

    def route(self, starts, ends, group, budget=60000):
        """starts/ends: (x of the first free track, y, side). Returns points and the two sides."""
        ys = sorted(set(self.gaps) | {round(p[1], 1) for p in starts + ends})
        at_y = {y: i for i, y in enumerate(ys)}
        xs = self.xs
        goal = {(self.near_x(p[0]), at_y[round(p[1], 1)]): p for p in ends}
        targets = [(xs[i], ys[j]) for i, j in goal]

        def guess(i, j):
            return min(abs(xs[i] - x) + abs(ys[j] - y) for x, y in targets)
        heap, best, back = [], {}, {}
        for p in starts:
            s = (self.near_x(p[0]), at_y[round(p[1], 1)], 0)
            best[s], back[s] = 0, (None, p)
            heapq.heappush(heap, (guess(s[0], s[1]), 0, s))
        steps = 0
        while heap:
            _, cost, state = heapq.heappop(heap)
            if cost > best.get(state, 1e18):
                continue
            i, j, way = state
            if (i, j) in goal and way == 0:
                points, s = [], state
                while True:
                    points.append((xs[s[0]], ys[s[1]]))
                    before, start = back[s]
                    if before is None:
                        break
                    s = before
                return points[::-1], start, goal[(i, j)]
            steps += 1
            if steps > budget:
                return None
            y, x = ys[j], xs[i]
            for k, way2 in ((i - 1, 0), (i + 1, 0), (j - 1, 1), (j + 1, 1)):
                if way2 == 0:
                    if not 0 <= k < len(xs):
                        continue
                    a, b = (xs[k], x) if k < i else (x, xs[k])
                    if self.hits(self.wall_h(y), a, b):
                        continue
                    extra = b - a + self.crowd(self.used_h.get(y, ()), a, b, group)
                    nxt = (k, j, 0)
                else:
                    if not 0 <= k < len(ys):
                        continue
                    a, b = (ys[k], y) if k < j else (y, ys[k])
                    if self.hits(self.walls_v[i], a, b):
                        continue
                    extra = b - a + self.crowd(self.used_v.get(x, ()), a, b, group)
                    nxt = (i, k, 1)
                total = cost + extra + (35 if way2 != way else 0)
                if total < best.get(nxt, 1e18):
                    best[nxt], back[nxt] = total, (state, back[state][1])
                    heapq.heappush(heap, (total + guess(nxt[0], nxt[1]), total, nxt))
        return None

    def keep(self, points, group):
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            if y1 == y2 and x1 != x2:
                self.used_h.setdefault(y1, []).append((min(x1, x2), max(x1, x2), group))
            elif x1 == x2 and y1 != y2:
                self.used_v.setdefault(x1, []).append((min(y1, y2), max(y1, y2), group))


def tidy(points):
    out = []
    for p in points:
        if out and abs(p[0] - out[-1][0]) < .1 and abs(p[1] - out[-1][1]) < .1:
            continue
        if len(out) > 1 and ((out[-1][0] == out[-2][0] == p[0]) or (out[-1][1] == out[-2][1] == p[1])):
            out[-1] = p
        else:
            out.append(p)
    return out


def junctions(routes):
    """Corners where links to the same key join. A dot there tells a join from a crossing."""
    ways, corners = {}, []
    for t, fk, points, *_ in routes:
        group = (table_id(fk.target), tuple(fk.ref_cols), fk.declared)
        lines = ways.setdefault(group, [])
        lines += list(zip(points, points[1:]))
        corners.append((group, points[1:-1]))
    out = []
    for group, points in corners:
        dots = []
        for x, y in points:
            seen = set()
            for (x1, y1), (x2, y2) in ways[group]:
                if y1 == y2 == y and min(x1, x2) <= x <= max(x1, x2):
                    seen |= {"left"} if min(x1, x2) < x else set()
                    seen |= {"right"} if max(x1, x2) > x else set()
                elif x1 == x2 == x and min(y1, y2) <= y <= max(y1, y2):
                    seen |= {"up"} if min(y1, y2) < y else set()
                    seen |= {"down"} if max(y1, y2) > y else set()
            if len(seen) > 2:
                dots.append((x, y))
        out.append(dots)
    return out


def path_of(points, radius=7, square=()):
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for a, b, c in zip(points, points[1:], points[2:]):
        r = 0 if b in square else min(radius, math.dist(a, b) / 2, math.dist(b, c) / 2)
        p = [b[k] + (a[k] - b[k]) * r / (math.dist(a, b) or 1) for k in (0, 1)]
        q = [b[k] + (c[k] - b[k]) * r / (math.dist(b, c) or 1) for k in (0, 1)]
        d += f"L{p[0]:.1f} {p[1]:.1f}Q{b[0]:.1f} {b[1]:.1f} {q[0]:.1f} {q[1]:.1f}"
    return d + f"L{points[-1][0]:.1f} {points[-1][1]:.1f}"


def end_mark(x, y, side, kind):
    """Crow's foot at a table edge. side is +1 when the link leaves to the right."""
    s = side
    ring = f'<circle class="ring" cx="{x + s * 14.5:.1f}" cy="{y:.1f}" r="3.5"/>'
    if kind == "many":
        return f'<path d="M{x:.1f} {y - 5:.1f}L{x + s * 11:.1f} {y:.1f}L{x:.1f} {y + 5:.1f}"/>' + ring
    bar = f'<path d="M{x + s * 7:.1f} {y - 5:.1f}V{y + 5:.1f}"/>'
    if kind == "bar":
        return bar
    if kind in ("maybe", "single"):
        return bar + ring
    return bar + f'<path d="M{x + s * 12:.1f} {y - 5:.1f}V{y + 5:.1f}"/>'


# ---------------------------------------------------------------------------- picture

class Picture:
    def __init__(self, tables, modules, mode, titles, collapse=(), compact=()):
        """tables: list of Table. modules: names in palette order. compact: tables drawn with keys only."""
        self.mode, self.modules = mode, modules
        self.boxes = {table_id(t): make_box(t, "keys" if t.key in compact else mode, titles[t.key]) for t in tables}
        drawn = {t.key for t in tables}
        self.links = [(t, fk) for t in tables for fk in t.fks
                      if fk.target.key in drawn and fk.target.key[1] not in collapse]
        groups = {}
        for t in tables:
            groups.setdefault(t.module, []).append(t)
        sizes, between = {}, {}
        for m, members in groups.items():
            names = {table_id(t) for t in members}
            inside = [(table_id(fk.target), table_id(t)) for t, fk in self.links
                      if table_id(t) in names and table_id(fk.target) in names]
            w, h = layout_module({table_id(t): self.boxes[table_id(t)] for t in members}, inside)
            sizes[m] = (w + 2 * PAD, h + 2 * PAD + TITLE - 14)
        for t, fk in self.links:
            if t.module != fk.target.module:
                pair = (t.module, fk.target.module)
                between[pair] = between.get(pair, 0) + 1
        spots = pack(sizes, between)
        self.areas = {m: (*spots[m], *sizes[m]) for m in groups}
        for m, members in groups.items():
            for t in members:
                b = self.boxes[table_id(t)]
                b.x += spots[m][0] + PAD
                b.y += spots[m][1] + PAD + TITLE - 14
        self.w = max(x + w for x, y, w, h in self.areas.values())
        self.h = max(y + h for x, y, w, h in self.areas.values())
        self.routes = self.route()

    def route(self):
        boxes = list(self.boxes.values())
        router = Router(boxes, (-20, -20, self.w + 20, self.h + 20))
        jobs = []
        for t, fk in self.links:
            a, b = self.boxes[table_id(t)], self.boxes[table_id(fk.target)]
            ya, yb = a.row_y(fk.cols[0]), b.row_y(fk.ref_cols[0] if fk.ref_cols else "")
            jobs.append((abs(a.x - b.x) + abs(ya - yb), len(jobs), t, fk, a, b, ya, yb))
        found = {}
        for _, n, t, fk, a, b, ya, yb in sorted(jobs, key=lambda j: j[:2]):
            first = TRACKS[0]
            starts = [(a.x + a.w + first, ya, 1), (a.x - first, ya, -1)]
            ends = [(b.x + b.w + first, yb, 1), (b.x - first, yb, -1)]
            if a is b:
                starts, ends = starts[:1], ends[:1]
            group = (table_id(fk.target), tuple(fk.ref_cols), fk.declared)
            hit = router.route(starts, ends, group)
            if hit:
                points, s, e = hit
                router.keep(points, group)
            else:
                s = starts[0] if a.x < b.x else starts[1]
                e = ends[1] if a.x < b.x else ends[0]
                mid = (s[0] + e[0]) / 2
                points = [(s[0], ya), (mid, ya), (mid, yb), (e[0], yb)]
            xa = a.x + (a.w if s[2] > 0 else 0)
            xb = b.x + (b.w if e[2] > 0 else 0)
            found[n] = (t, fk, tidy([(xa, round(ya, 1))] + points + [(xb, round(yb, 1))]), s[2], e[2])
        return [found[n] for n in sorted(found)]

    def body(self):
        """The drawing without the <svg> shell; classes only, so a page can recolour it."""
        out = []
        for m, (x, y, w, h) in self.areas.items():
            c = self.modules.index(m) % PALETTE if m else "x"
            label = m.replace("_", " ") if m else "Outside this set"
            out.append(f'<g class="area c{c}" data-m="{escape(m)}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14"/>'
                       f'<text x="{x + PAD:.1f}" y="{y + 32:.1f}">{escape(label[:1].upper() + label[1:])}</text></g>')
        ends = {}                                   # links that share an end share its mark
        for t, fk, points, *_ in self.routes:
            ends.setdefault(points[-1], set()).add(cardinality(t, fk)[0])
        for (t, fk, points, sa, sb), dots in zip(self.routes, junctions(self.routes)):
            parent, child = cardinality(t, fk)
            kind = "" if fk.declared else " guess"
            tip = f"{t.name}.{', '.join(fk.cols)} → {fk.target.name}{'.' + ', '.join(fk.ref_cols) if fk.ref_cols else ''}"
            tip += "" if fk.declared else f" (not declared; {fk.reason})"
            out.append(f'<g class="link{kind}" data-c="{escape(table_id(t))}" data-p="{escape(table_id(fk.target))}">'
                       f'<title>{escape(tip)}</title><path class="hit" d="{path_of(points)}"/><path class="line" d="{path_of(points, square=dots)}"/>'
                       + "".join(f'<circle class="join" cx="{x:.1f}" cy="{y:.1f}" r="2.8"/>' for x, y in dots)
                       + end_mark(*points[0], sa, "many" if child == "many" else "single")
                       + end_mark(*points[-1], sb, parent if len(ends[points[-1]]) == 1 else "bar") + "</g>")
        for name, b in self.boxes.items():
            t = b.table
            c = self.modules.index(t.module) % PALETTE if t.module else "x"
            g = [f'<g class="table c{c}{" missing" if t.missing else ""}" data-t="{escape(name)}" data-m="{escape(t.module)}" '
                 f'transform="translate({b.x:.1f} {b.y:.1f})">',
                 f'<rect class="card" width="{b.w:.1f}" height="{b.h:.1f}" rx="8"/>',
                 f'<path class="head" d="M0 {HEAD}V8a8 8 0 0 1 8-8H{b.w - 8:.1f}a8 8 0 0 1 8 8V{HEAD}Z"/>',
                 f'<text class="title" x="12" y="21">{escape(b.title)}</text>']
            for i, r in enumerate(b.rows):
                y = HEAD + ROW * i + 3
                for k, key in enumerate(r["keys"][:2] if "PK" in r["keys"] else r["keys"][:1]):
                    g.append(f'<text class="key {key.lower()}" x="{12 + 18 * k}" y="{y + 14.5}">{key}</text>')
                g.append(f'<text class="col{" opt" if r["nullable"] else ""}" x="{b.indent}" y="{y + 15}">{escape(r["name"])}</text>')
                g.append(f'<text class="type" x="{b.w - 16:.1f}" y="{y + 15}">{escape(r["type"])}</text>')
                if r["service"]:
                    g.append(f'<circle class="new" cx="{b.w - 8:.1f}" cy="{y + 11}" r="2.6"><title>added or changed by a service script</title></circle>')
            if b.note:
                g.append(f'<text class="note" x="12" y="{HEAD + ROW * len(b.rows) + 17}">{escape(b.note)}</text>')
            out.append("".join(g) + "</g>")
        return "\n".join(out)


LIGHT = [("#dbe7fb", "#1d4b99", "#f5f8fd"), ("#d6eee3", "#17603f", "#f3faf6"), ("#fbe3d0", "#8f4310", "#fdf8f3"),
         ("#e8defa", "#573099", "#f9f6fd"), ("#f9dbe3", "#97274b", "#fdf5f7"), ("#d3ecf0", "#135d6b", "#f2f9fa"),
         ("#f4e8bd", "#6d5406", "#fcfaf0"), ("#e1e6d3", "#4b5a20", "#f8f9f4")]
GREY = ("#e6e7ea", "#4a4f59", "#f7f7f8")


def light_css():
    """Plain colours for the .svg and .png files (no CSS variables: many viewers ignore them)."""
    font = "font-family:Arial,Helvetica,sans-serif"
    css = [f"text{{{font}}}", ".card{fill:#fff;stroke:#c9ced8}", ".title{font-size:13px;font-weight:700}",
           ".col{font-size:12px;fill:#1f2430}", ".opt{fill:#5d6575}", ".type{font-size:11px;fill:#7a8292;text-anchor:end}",
           ".key{font-size:9.5px;font-weight:700}", ".pk{fill:#9a6700}", ".fk{fill:#2f5fb3}", ".uk{fill:#6b7280}",
           ".note{font-size:11px;fill:#7a8292;font-style:italic}", ".ref{fill:#b35900}", ".new{fill:#c2255c}", ".hit{fill:none;stroke:none}",
           ".link path,.link circle{fill:none;stroke:#6b7385;stroke-width:1.4}", ".link .ring{fill:#fff}", ".link .hit{stroke:none}",
           ".link .join{fill:#6b7385;stroke:none}", ".guess path,.guess circle{stroke:#b35900}", ".guess .join{fill:#b35900}", ".guess .line{stroke-dasharray:6 4}", ".guess .hit{stroke:none}", ".missing .card{stroke-dasharray:5 4}",
           ".area text{font-size:16px;font-weight:700}", ".caption{font-size:12px;fill:#5d6575}", ".heading{font-size:20px;font-weight:700;fill:#1f2430}"]
    for i, (head, ink, area) in list(enumerate(LIGHT)) + [("x", GREY)]:
        css += [f".c{i} .head{{fill:{head}}}", f".c{i} .title,.area.c{i} text{{fill:{ink}}}", f".area.c{i} rect{{fill:{area};stroke:{head}}}"]
    return "".join(css)


def standalone(picture, title, caption):
    m, top = 40, 84
    w, h = picture.w + 2 * m, picture.h + top + m + 34
    ly = h - 26
    legend = (f'<g class="link"><path class="line" d="M{m} {ly}h64"/>' + end_mark(m, ly, 1, "one") + end_mark(m + 64, ly, -1, "many") +
              f'</g><text class="caption" x="{m + 74}" y="{ly + 4}">one to many</text>'
              f'<g class="link guess"><path class="line" d="M{m + 170} {ly}h44"/></g>'
              f'<text class="caption" x="{m + 222}" y="{ly + 4}">"ref": link found from the column name, not a foreign key</text>'
              f'<circle class="new" cx="{m + 556}" cy="{ly}" r="3"/>'
              f'<text class="caption" x="{m + 566}" y="{ly + 4}">added or changed by a service script</text>')
    w = max(w, m + 800)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">'
            f'<style>{light_css()}</style><rect width="100%" height="100%" fill="#fff"/>'
            f'<text class="heading" x="{m}" y="42">{escape(title)}</text><text class="caption" x="{m}" y="63">{escape(caption)}</text>'
            f'<g transform="translate({m} {top})">{picture.body()}</g>{legend}</svg>')
