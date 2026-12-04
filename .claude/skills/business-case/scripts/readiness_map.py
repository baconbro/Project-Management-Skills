#!/usr/bin/env python3
"""Score a business case and render its readiness map. Standard library only.

The readiness map records, for every field of the business case, what the documents received
so far provide, where that content came from, how complete and how reliable it is, and what is
still missing; and for every deliverable that must produce the missing content, who does it
and by when. This script checks that record, turns it into a score out of 100, a list of
blockers and a dated plan, compares it with the previous run, and writes the page.

Input: the data as JSON (see assets/readiness-data-template.json), or a readiness page
written by an earlier run (the data is read back out of it), or '-' for JSON on stdin.

Ratings
  readiness  covered | partial | thin | missing      how much of the field the documents give
  quality    sound | unverified | weak               how far that content can be relied on
  effort     light | medium | heavy                  work still to do on a deliverable
  status     not started | in progress | done        state of a deliverable

Score
  field points = weight x readiness x quality
      readiness: covered 1.0, partial 0.6, thin 0.3, missing 0
      quality:   sound 1.0, unverified 0.8, weak 0.5
  score        = 100 x sum(points) / sum(weight)
  completeness = 100 x sum(weight x readiness) / sum(weight)
  evidence     = 100 x sum(points) / sum(weight x readiness)
  A blocker is a decision-critical field (weight 2 or more) that is thin, missing or weak.
  Verdict: "ready" at meta.ready_at (default 85) with no blocker; "nearly" at that score with
  blockers; "draft" from meta.draft_at (default 60); otherwise "early".

No invention: a field rated above "missing" must say what the documents give ("have") and
cite at least one source in "from", and every source must start with the id of an entry in
"documents" (the outline, a report, the desk research, a named person's statement, a script
output). A field that cannot cite a source is a gap, and the check fails until it is rated so.

Exit codes: 0 ok; 1 the data fails a check (the problems are listed, nothing is written);
2 the input cannot be read (error: ... on stderr).

Examples (from the repository root)
  python .claude/skills/business-case/scripts/readiness_map.py .claude/skills/business-case/assets/readiness-data-sample.json
  python .claude/skills/business-case/scripts/readiness_map.py my-readiness.json --html business-case-readiness.html --draft business-case-draft.md
  python .claude/skills/business-case/scripts/readiness_map.py business-case-readiness.html --data-out my-readiness.json
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import sys

READINESS = {"covered": 1.0, "partial": 0.6, "thin": 0.3, "missing": 0.0}
QUALITY = {"sound": 1.0, "unverified": 0.8, "weak": 0.5}
EFFORT = ("light", "medium", "heavy")
STATUS = ("not started", "in progress", "done")
DEFAULT_DAYS = {"light": [1, 2], "medium": [3, 5], "heavy": [6, 10]}
DATA_RE = re.compile(r'(<script[^>]*\bid="readiness-data"[^>]*>)(.*?)(</script>)', re.S)
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TEMPLATE = os.path.join(os.path.dirname(HERE), "assets", "readiness-map-template.html")
FORMULA = ("Each field scores weight x readiness (covered 1, partial 0.6, thin 0.3, missing 0) x quality "
           "(sound 1, unverified 0.8, weak 0.5). The score is the points earned as a share of the points available.")


class InputError(Exception):
    pass


def read_text(path):
    try:
        if path == "-":
            raw = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as fh:
                raw = fh.read()
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc.strerror or exc}")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise InputError(f"{path} is not UTF-8 text")
    if not text.strip():
        raise InputError(f"{path} is empty")
    return text


def load_data(path):
    text = read_text(path)
    if text.lstrip().startswith("<"):
        m = DATA_RE.search(text)
        if not m:
            raise InputError(f"{path} looks like a page but has no readiness data block "
                             '(a script tag with id="readiness-data")')
        text = m.group(2)
    try:
        data = json.loads(text, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(f"{c} is not allowed")))
    except ValueError as exc:
        raise InputError(f"{path} does not hold valid JSON: {exc}")
    if not isinstance(data, dict):
        raise InputError(f"{path}: the data must be one JSON object with meta, documents, deliverables and sections")
    if not isinstance(data.get("sections"), list) or not data["sections"]:
        raise InputError(f"{path}: the data has no sections, so there is no business case field to rate")
    return data


def as_list(x):
    if x is None or x == "":
        return []
    return x if isinstance(x, list) else [x]


def parse_date(value):
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError:
        return None


def number(value, default=None):
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)) and value == value and value not in (float("inf"), float("-inf")):
        return value
    return default


def validate(data):
    """Return the list of problems; normalise the data in place where a default is safe."""
    issues = []
    meta = data.setdefault("meta", {})
    if not isinstance(meta, dict):
        return ["meta must be an object"]
    for key in ("assessed_on", "target_date", "week1_starts"):
        if meta.get(key) and not parse_date(meta[key]):
            issues.append(f"meta.{key} '{meta[key]}' is not a date written YYYY-MM-DD")
    if not meta.get("assessed_on"):
        issues.append("meta.assessed_on is missing: give the date of this assessment (YYYY-MM-DD)")
    days = meta.setdefault("effort_days", DEFAULT_DAYS)
    for e in EFFORT:
        rng = days.get(e) if isinstance(days, dict) else None
        if not (isinstance(rng, list) and len(rng) == 2 and all(number(v) is not None and v >= 0 for v in rng) and rng[0] <= rng[1]):
            issues.append(f"meta.effort_days.{e} must be two numbers [low, high]")

    doc_ids = []
    for i, d in enumerate(as_list(data.get("documents")), 1):
        if not isinstance(d, dict) or not str(d.get("id") or "").strip():
            issues.append(f"documents entry {i} needs an id and a name")
            continue
        d["id"] = str(d["id"]).strip()
        if d["id"] in doc_ids:
            issues.append(f"document id '{d['id']}' is used twice")
        doc_ids.append(d["id"])
        if not str(d.get("name") or "").strip():
            issues.append(f"document {d['id']} has no name")

    def cited(ref):
        ref = str(ref).strip()
        return any(ref == i or ref.startswith(i + " ") or ref.startswith(i + ",") or ref.startswith(i + ":") for i in doc_ids)

    deliverables = as_list(data.get("deliverables"))
    ids = {}
    weeks_declared = number(meta.get("weeks"))
    for i, d in enumerate(deliverables, 1):
        if not isinstance(d, dict) or not str(d.get("id") or "").strip():
            issues.append(f"deliverables entry {i} needs an id")
            continue
        d["id"] = str(d["id"]).strip()
        tag = f"deliverable {d['id']}"
        if d["id"] in ids:
            issues.append(f"deliverable id '{d['id']}' is used twice")
        ids[d["id"]] = d
        if d.get("readiness") not in READINESS:
            issues.append(f"{tag}: readiness '{d.get('readiness')}' is not one of {', '.join(READINESS)}")
        if d.get("effort") not in EFFORT:
            issues.append(f"{tag}: effort '{d.get('effort')}' is not one of {', '.join(EFFORT)}")
        d.setdefault("status", "not started")
        if d["status"] not in STATUS:
            issues.append(f"{tag}: status '{d['status']}' is not one of {', '.join(STATUS)}")
        week, span = number(d.get("week")), number(d.get("weeks", 1))
        if week is None or week < 1 or int(week) != week:
            issues.append(f"{tag}: week must be a whole number from 1")
        elif span is None or span < 1 or int(span) != span:
            issues.append(f"{tag}: weeks (the span) must be a whole number from 1")
        else:
            d["week"], d["weeks"] = int(week), int(span)
            if weeks_declared and d["week"] + d["weeks"] - 1 > weeks_declared:
                issues.append(f"{tag}: it ends in week {d['week'] + d['weeks'] - 1}, after the {int(weeks_declared)} weeks of meta.weeks")
        d["missing"] = [str(x) for x in as_list(d.get("missing"))]
        d["from"] = [str(x) for x in as_list(d.get("from"))]
        for ref in d["from"]:
            if not cited(ref):
                issues.append(f"{tag}: source '{ref}' does not start with the id of a listed document")
    for d in deliverables:
        if isinstance(d, dict):
            d["depends_on"] = [str(x) for x in as_list(d.get("depends_on"))]
            for dep in d["depends_on"]:
                if dep not in ids:
                    issues.append(f"deliverable {d.get('id')}: depends_on names '{dep}', which is not a deliverable")

    seen = set()
    n_fields = 0
    for s in data["sections"]:
        if not isinstance(s, dict):
            issues.append("every section must be an object with a name and its fields")
            continue
        for f in as_list(s.get("fields")):
            if not isinstance(f, dict) or not str(f.get("id") or "").strip():
                issues.append(f"section '{s.get('name')}': a field has no id")
                continue
            n_fields += 1
            f["id"] = str(f["id"]).strip()
            tag = f"field {f['id']} ({f.get('name', '')})"
            if f["id"] in seen:
                issues.append(f"field id '{f['id']}' is used twice")
            seen.add(f["id"])
            w = number(f.get("weight", 1))
            if w is None or w <= 0:
                issues.append(f"{tag}: weight must be a number above 0")
            else:
                f["weight"] = w
            r = f.get("readiness")
            if r not in READINESS:
                issues.append(f"{tag}: readiness '{r}' is not one of {', '.join(READINESS)}")
                continue
            f["missing"] = [str(x) for x in as_list(f.get("missing"))]
            f["issues"] = [str(x) for x in as_list(f.get("issues"))]
            f["from"] = [str(x) for x in as_list(f.get("from"))]
            f["produced_by"] = [str(x) for x in as_list(f.get("produced_by"))]
            for did in f["produced_by"]:
                if did not in ids:
                    issues.append(f"{tag}: produced_by names '{did}', which is not a deliverable")
            if r == "missing":
                f["quality"] = None
                if f["from"]:
                    issues.append(f"{tag}: it is rated missing but cites a source; rate what the source gives, or remove the citation")
            else:
                f.setdefault("quality", "unverified")
                if f["quality"] not in QUALITY:
                    issues.append(f"{tag}: quality '{f['quality']}' is not one of {', '.join(QUALITY)}")
                if not str(f.get("have") or "").strip():
                    issues.append(f"{tag}: it is rated {r} but 'have' is empty; say what the documents give, or rate it missing")
                if not f["from"]:
                    issues.append(f"{tag}: it is rated {r} but cites no source; content with no source is a gap, so rate it missing or cite the document")
                for ref in f["from"]:
                    if not cited(ref):
                        issues.append(f"{tag}: source '{ref}' does not start with the id of a listed document")
                if f.get("quality") == "weak" and not f["issues"]:
                    issues.append(f"{tag}: quality is weak but no issue says why")
                if r != "covered" and not f["missing"]:
                    issues.append(f"{tag}: it is rated {r} but 'missing' is empty; list what is still needed")
    if n_fields == 0:
        issues.append("the sections hold no fields")
    return issues


def field_rank(f):
    return READINESS[f["readiness"]] * (QUALITY[f["quality"]] if f.get("quality") else 0.0)


def snapshot(f):
    return f["readiness"] + ("/" + f["quality"] if f.get("quality") else "")


def snap_rank(s):
    r, _, q = s.partition("/")
    return READINESS.get(r, 0.0) * QUALITY.get(q, 0.0 if r == "missing" else 0.8)


def compute(data):
    meta = data["meta"]
    fields = [(s, f) for s in data["sections"] for f in as_list(s.get("fields"))]
    deliverables = as_list(data.get("deliverables"))
    total_w = sum(f["weight"] for _, f in fields)
    pts = sum(f["weight"] * field_rank(f) for _, f in fields)
    comp = sum(f["weight"] * READINESS[f["readiness"]] for _, f in fields)
    score = round(100 * pts / total_w)
    counts_f = {k: 0 for k in READINESS}
    counts_q = {k: 0 for k in QUALITY}
    for _, f in fields:
        counts_f[f["readiness"]] += 1
        if f.get("quality"):
            counts_q[f["quality"]] += 1
    counts_d = {k: 0 for k in READINESS}
    counts_e = {k: 0 for k in EFFORT}
    counts_s = {k: 0 for k in STATUS}
    for d in deliverables:
        counts_d[d["readiness"]] += 1
        counts_e[d["effort"]] += 1
        counts_s[d["status"]] += 1

    sections = []
    for s in data["sections"]:
        fs = as_list(s.get("fields"))
        w = sum(f["weight"] for f in fs)
        if w:
            sections.append({"ref": s.get("ref", ""), "name": s.get("name", ""), "fields": len(fs), "weight": w,
                             "score": round(100 * sum(f["weight"] * field_rank(f) for f in fs) / w)})

    blockers = []
    for s, f in fields:
        if f["weight"] >= 2:
            why = f["readiness"] if f["readiness"] in ("thin", "missing") else ("weak" if f.get("quality") == "weak" else None)
            if why:
                blockers.append({"id": f["id"], "name": f.get("name", ""), "section": s.get("ref", ""), "why": why})

    ready_at = number(meta.get("ready_at"), 85)
    draft_at = number(meta.get("draft_at"), 60)
    if score >= ready_at and not blockers:
        verdict = ("ready", "Ready for the gate")
    elif score >= ready_at:
        verdict = ("nearly", "Nearly ready: close the blockers")
    elif score >= draft_at:
        verdict = ("draft", "Draft: gaps to close")
    else:
        verdict = ("early", "Early: mostly gaps")

    # points each open deliverable can still add: a field's gap is shared by the open deliverables that produce it
    gains = {d["id"]: 0.0 for d in deliverables}
    is_open = {d["id"]: d["status"] != "done" for d in deliverables}
    unassigned = 0.0
    stranded = []
    for s, f in fields:
        gap = 100.0 * f["weight"] * (1.0 - field_rank(f)) / total_w
        producers = [x for x in f["produced_by"] if x in gains]
        owners = [x for x in producers if is_open[x]]
        if owners:
            for x in owners:
                gains[x] += gap / len(owners)
        else:
            unassigned += gap
            if producers and gap >= 0.5:
                stranded.append(f"{f['id']} {f.get('name', '')} ({s.get('ref', '')}): every deliverable that produces it is done, "
                                f"but it is still {snapshot(f).replace('/', ', ')}")

    days = meta["effort_days"]
    lo = sum(days[d["effort"]][0] for d in deliverables)
    hi = sum(days[d["effort"]][1] for d in deliverables)
    open_d = [d for d in deliverables if d["status"] != "done"]
    rlo = sum(days[d["effort"]][0] for d in open_d)
    rhi = sum(days[d["effort"]][1] for d in open_d)

    start = parse_date(meta.get("week1_starts")) if meta.get("week1_starts") else None
    target = parse_date(meta.get("target_date")) if meta.get("target_date") else None
    today = parse_date(meta.get("assessed_on"))
    n_weeks = int(number(meta.get("weeks"), 0) or max([d["week"] + d["weeks"] - 1 for d in deliverables] or [1]))
    by_id = {d["id"]: d for d in deliverables}
    rows, flags = [], []
    load = [0.0] * (n_weeks + 1)
    last_due = None
    for d in sorted(deliverables, key=lambda x: (x["week"] + x["weeks"] - 1, x["week"], x["id"])):
        end = d["week"] + d["weeks"] - 1
        due = (start + dt.timedelta(days=7 * (end - 1) + 4)) if start else None
        row_flags = []
        if d["status"] != "done":
            mid = sum(days[d["effort"]]) / 2.0
            for w in range(d["week"], end + 1):
                if w <= n_weeks:
                    load[w] += mid / d["weeks"]
            if due and today and due < today:
                row_flags.append("overdue")
            if due and target and due > target:
                row_flags.append("due after the gate")
            for dep in d["depends_on"]:
                p = by_id.get(dep)
                if p and p["status"] != "done" and p["week"] + p["weeks"] - 1 > end:
                    row_flags.append(f"due before {p['id']}, which it depends on")
            if due and (last_due is None or due > last_due):
                last_due = due
        rows.append({"id": d["id"], "name": d.get("name", ""), "week": d["week"], "week_end": end,
                     "due": due.isoformat() if due else None, "owner": d.get("owner", ""), "status": d["status"],
                     "effort": d["effort"], "gain": round(gains[d["id"]], 1), "flags": row_flags})
        for fl in row_flags:
            flags.append(f"{d['id']} {d.get('name', '')}: {fl}")
    capacity = number(meta.get("capacity_days_per_week"))
    weeks = []
    for w in range(1, n_weeks + 1):
        over = bool(capacity and load[w] > capacity + 1e-9)
        weeks.append({"week": w, "starts": (start + dt.timedelta(days=7 * (w - 1))).isoformat() if start else None,
                      "load": round(load[w], 1), "over": over})
        if over:
            flags.append(f"Week {w}: about {load[w]:.1f} days of work for {capacity:g} available")
    slack = (target - last_due).days if (target and last_due) else None
    if capacity and n_weeks:
        avail = capacity * sum(1 for w in weeks if not today or not w["starts"] or parse_date(w["starts"]) + dt.timedelta(days=4) >= today)
        if rlo > avail:
            flags.append(f"Work left is {rlo:g} to {rhi:g} days; about {avail:g} days of capacity remain before the gate")
    flags.extend(stranded)
    if unassigned >= 0.5:
        flags.append(f"{unassigned:.1f} points sit in fields that no open deliverable produces")

    history = [h for h in as_list(data.get("history")) if isinstance(h, dict) and h.get("date") != meta.get("assessed_on")]
    changes = None
    if history:
        prev = history[-1]
        before = prev.get("fields") or {}
        up, down = [], []
        for s, f in fields:
            old = before.get(f["id"])
            if old is None or old == snapshot(f):
                continue
            entry = {"id": f["id"], "name": f.get("name", ""), "section": s.get("ref", ""), "from": old, "to": snapshot(f)}
            (up if field_rank(f) > snap_rank(old) else down).append(entry)
        changes = {"since": prev.get("date"), "score_from": prev.get("score"),
                   "delta": score - prev["score"] if isinstance(prev.get("score"), (int, float)) else None, "up": up, "down": down}

    return {
        "score": score, "completeness": round(100 * comp / total_w), "evidence": round(100 * pts / comp) if comp else 0,
        "verdict": {"code": verdict[0], "label": verdict[1], "ready_at": ready_at, "draft_at": draft_at},
        "counts": {"fields": counts_f, "quality": counts_q, "deliverables": counts_d, "effort": counts_e, "status": counts_s},
        "sections": sections, "blockers": blockers,
        "days": {"low": lo, "high": hi, "remaining_low": rlo, "remaining_high": rhi},
        "plan": {"rows": rows, "weeks": weeks, "capacity": capacity, "last_due": last_due.isoformat() if last_due else None,
                 "slack_days": slack, "flags": flags},
        "unassigned_gain": round(unassigned, 1), "changes": changes, "formula": FORMULA,
    }


def update_history(data, computed):
    meta = data["meta"]
    history = [h for h in as_list(data.get("history")) if isinstance(h, dict) and h.get("date") != meta["assessed_on"]]
    history.append({"date": meta["assessed_on"], "score": computed["score"], "completeness": computed["completeness"],
                    "evidence": computed["evidence"], "counts": dict(computed["counts"]["fields"]),
                    "fields": {f["id"]: snapshot(f) for s in data["sections"] for f in as_list(s.get("fields"))}})
    history.sort(key=lambda h: str(h.get("date")))
    data["history"] = history
    meta["run"] = len(history)


def render_html(template_path, data):
    template = read_text(template_path)
    m = DATA_RE.search(template)
    if not m:
        raise InputError(f"{template_path} has no readiness data block to fill")
    body = json.dumps(data, indent=1, ensure_ascii=False).replace("</", "<\\/")
    return template[:m.start(2)] + "\n" + body + "\n" + template[m.end(2):]


def draft_markdown(data, computed):
    meta = data["meta"]
    out = [f"# Business case draft: {meta.get('project', '')}", "",
           f"> Built on {meta['assessed_on']} from the readiness data: score {computed['score']} / 100 "
           f"({computed['verdict']['label']}). Every statement comes from the cited source; "
           "nothing is filled in where the documents are silent.", ""]
    for s in data["sections"]:
        out += [f"## {s.get('ref', '')} · {s.get('name', '')}".replace("  ", " ").strip(), "",
                "| Field | Content | Source | To complete |", "|---|---|---|---|"]
        for f in as_list(s.get("fields")):
            def cell(x):
                return str(x).replace("|", "\\|").replace("\n", " ")
            if f["readiness"] == "missing":
                content, src = "**Missing.**", ""
            else:
                content, src = cell(f.get("draft") or f.get("have")), cell("; ".join(f["from"]))
            todo = [x for x in f["missing"]] + ["Check: " + x for x in f["issues"]]
            if f.get("quality") == "unverified" and f["readiness"] != "missing":
                todo.append("Validate with its owner.")
            out.append(f"| **{cell(f.get('name', ''))}** | {content} | {src} | {cell(' '.join(todo)) or 'Nothing.'} |")
        out.append("")
    return "\n".join(out)


def summary_lines(data, c, md=False):
    meta = data["meta"]
    b = "**" if md else ""
    L = []
    title = f"Business case readiness: {meta.get('project', '')} (as of {meta['assessed_on']}, run {meta.get('run', 1)})"
    L.append(("# " + title) if md else title)
    if md:
        L.append("")
    L.append(f"{b}Score: {c['score']} / 100{b}  ({c['verdict']['label']})   completeness {c['completeness']}%   "
             f"evidence {c['evidence']}%   ready at {c['verdict']['ready_at']:g}")
    ch = c["changes"]
    if ch and ch["delta"] is not None:
        L.append(f"Since {ch['since']}: {ch['score_from']} -> {c['score']} ({ch['delta']:+d}); "
                 f"{len(ch['up'])} field(s) up, {len(ch['down'])} down")
    cf, cq = c["counts"]["fields"], c["counts"]["quality"]
    L.append(f"Fields: {sum(cf.values())}   covered {cf['covered']}  partial {cf['partial']}  thin {cf['thin']}  "
             f"missing {cf['missing']}   |   quality: sound {cq['sound']}  unverified {cq['unverified']}  weak {cq['weak']}")
    L.append("")
    L.append(f"Blockers (decision-critical fields that are thin, missing or weak): {len(c['blockers'])}")
    for x in c["blockers"]:
        L.append(f"  {'- ' if md else ''}{x['id']} {x['name']} ({x['section']}): {x['why']}")
    L.append("")
    L.append("Score by section:")
    width = max([len(f"{s['ref']} {s['name']}") for s in c["sections"]] or [0])
    for s in c["sections"]:
        L.append(f"  {'- ' if md else ''}{(s['ref'] + ' ' + s['name']).ljust(width)}  {s['score']:>3}")
    L.append("")
    d, p = c["days"], c["plan"]
    cs = c["counts"]["status"]
    line = (f"Plan: {sum(cs.values())} deliverables, {cs['done']} done; work left {d['remaining_low']:g} to "
            f"{d['remaining_high']:g} person-days")
    if p["last_due"]:
        line += f"; last due {p['last_due']}"
    if meta.get("target_date"):
        line += f"; gate {meta['target_date']}"
    if p["slack_days"] is not None:
        line += f" ({p['slack_days']} days of slack)"
    L.append(line)
    nw = max([len(r["name"]) for r in p["rows"]] or [0])
    for r in p["rows"]:
        wk = f"W{r['week']}" + (f"-{r['week_end']}" if r["week_end"] != r["week"] else "")
        L.append(f"  {'- ' if md else ''}{wk:<6} {r['due'] or '':<10}  {r['name'].ljust(nw)}  {r['effort']:<6}  "
                 f"{(r['owner'] or '-'):<16}  {r['status']:<11}  +{r['gain']:.1f} pts")
    if p["flags"]:
        L.append("")
        L.append("Flags:")
        for fl in p["flags"]:
            L.append(f"  - {fl}")
    return L


def fields_csv(data):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["section", "id", "field", "weight", "readiness", "quality", "points", "max_points", "produced_by",
                "sources", "missing", "issues"])
    for s in data["sections"]:
        for f in as_list(s.get("fields")):
            w.writerow([s.get("ref", ""), f["id"], f.get("name", ""), f"{f['weight']:g}", f["readiness"], f.get("quality") or "",
                        f"{f['weight'] * field_rank(f):.2f}", f"{f['weight']:g}", " ".join(f["produced_by"]), "; ".join(f["from"]),
                        len(f["missing"]), len(f["issues"])])
    return buf.getvalue().rstrip("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Score a business case out of 100 and render its readiness map: what the documents give, "
                    "what is missing or unreliable, and who does what by when.",
        epilog=__doc__.split("\n\n", 1)[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", help="readiness data as JSON, a readiness page from an earlier run, or '-' for JSON on stdin")
    parser.add_argument("--html", metavar="OUT.html", help="write the readiness page")
    parser.add_argument("--data-out", metavar="OUT.json", help="write the data with its score, plan and history")
    parser.add_argument("--draft", metavar="OUT.md", help="write the business case draft built from the same data")
    parser.add_argument("--template", metavar="PAGE.html", default=DEFAULT_TEMPLATE,
                        help="page to fill (default: the template bundled with the skill)")
    parser.add_argument("--no-history", action="store_true", help="score without recording this run in the history")
    parser.add_argument("--format", choices=("table", "json", "csv", "md"), default="table",
                        help="what to print: summary table (default), json, csv (one row per field) or md")
    args = parser.parse_args(argv)

    try:
        data = load_data(args.path)
        problems = validate(data)
        if problems:
            print(f"The readiness data fails {len(problems)} check(s); nothing was written:")
            for p in problems:
                print(f"  - {p}")
            return 1
        computed = compute(data)
        if not args.no_history:
            update_history(data, computed)
        else:
            data["meta"].setdefault("run", len(as_list(data.get("history"))) or 1)
        data["computed"] = computed
        outputs = []
        if args.html:
            page = render_html(args.template, data)
            outputs.append((args.html, page))
        if args.data_out:
            outputs.append((args.data_out, json.dumps(data, indent=1, ensure_ascii=False) + "\n"))
        if args.draft:
            outputs.append((args.draft, draft_markdown(data, computed) + "\n"))
        for path, text in outputs:
            try:
                with open(path, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(text)
            except OSError as exc:
                raise InputError(f"cannot write {path}: {exc.strerror or exc}")
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps({"project": data["meta"].get("project"), "assessed_on": data["meta"]["assessed_on"],
                          "run": data["meta"].get("run"), **computed}, indent=1, ensure_ascii=False))
    elif args.format == "csv":
        print(fields_csv(data))
    else:
        print("\n".join(summary_lines(data, computed, md=args.format == "md")))
    for path, _ in outputs:
        print(f"wrote {path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
