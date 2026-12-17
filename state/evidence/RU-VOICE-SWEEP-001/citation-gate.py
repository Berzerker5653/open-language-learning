#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P2: citation gate, batch 1 (evidence-only, local run).

Adjudicates the priority stress forms through the established evidence stack:
  (1) Zalizniak table via scripts/check-ru-stress-paradigm.py explain()
  (2) ru-stress-verified.jsonl curated sidecar (base scan)
  (3) external citation: ru.wiktionary.org API (action=parse, redirects=1,
      formatversion=2), form page first, then lemma page(s); every marked
      variant whose stripped base matches the query form is recorded with
      page title + URL + fetched_at (card: sources recorded per flag).

Priority list (deterministic order):
  - p14 marked tokens whose explain() verdict is not CORROBORATED
    (expected: the стои́т mark-table-mismatch row)
  - S3's 21 risk tokens (espeak-vs-table heteronym surfaces, piper rows)
  - top-frequency citation-tier forms: count>=3, then count==2 alphabetical,
    filled up to 75 citation forms.

Resumable: citations-batch1.jsonl is append+flush per form; re-runs skip
forms already present. --limit N processes at most N unprocessed forms.
Run under the repo venv (.venv/bin/python) for pymorphy3.
"""
import argparse
import datetime
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = "/home/hunter/game-dev/LTS"
EV = os.path.join(ROOT, "state", "evidence", "RU-VOICE-SWEEP-001")
GATE_PATH = os.path.join(ROOT, "scripts", "check-ru-stress-paradigm.py")
API = "https://ru.wiktionary.org/w/api.php"
UA = "LTS-voice-sweep/1.0 (RU-VOICE-SWEEP-001, kanban t_bc072013; local research)"
DELAY = 1.5
CIT_FILL = 75


def load_gate():
    spec = importlib.util.spec_from_file_location("ru_gate", GATE_PATH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for attempt in (1, 2, 3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            last = "HTTP %d" % e.code
            if e.code == 429 and attempt < 3:
                time.sleep(8 * attempt)
                continue
            return None, last
        except Exception as e:
            last = "%s: %s" % (type(e).__name__, e)
            if attempt == 1:
                time.sleep(3)
                continue
            return None, last
    return None, last or "exhausted"


def fetch_wikt(page):
    q = urllib.parse.urlencode({"action": "parse", "page": page,
                                "prop": "wikitext", "format": "json",
                                "formatversion": "2", "redirects": "1"})
    data, err = http_get_json(API + "?" + q)
    if err:
        return None, err
    p = data.get("parse")
    if not isinstance(p, dict):
        return None, "api-error:" + json.dumps(data.get("error", {}), ensure_ascii=False)[:160]
    return {"title": p.get("title"), "wikitext": p.get("wikitext", "")}, None


def scan_variants(gate, wikitext, base):
    out, seen = [], set()
    for tok in gate.TOK.findall(wikitext):
        b, ap = gate.split_accent(tok)
        if b == base and ap:
            key = gate.nf(tok)
            if key not in seen:
                seen.add(key)
                out.append({"variant": key, "placement": sorted(ap)})
    return out


def build_priority(gate, an):
    priority = []
    # --- p14 marked tokens (from census text; non-corroborated only) ---
    census = {}
    for line in open(os.path.join(EV, "census-rows.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            census[r["id"]] = r
    p14 = census.get("ru.sent.cp.p14")
    if p14 is None:
        print("WARNING: ru.sent.cp.p14 not in census", file=sys.stderr)
    else:
        table_tuple = gate.load_table()
        for tok in gate.TOK.findall(p14.get("text", "")):
            b, ap = gate.split_accent(tok)
            if not ap:
                continue
            ex = gate.explain(tok, table=table_tuple, vmap=gate.load_verified(), an=an)
            if ex.get("verdict") != "CORROBORATED":
                priority.append((tok, "p14-marked", ["ru.sent.cp.p14"]))
    # --- S3 risk tokens ---
    s3 = json.load(open(os.path.join(EV, "s3-summary.json"), encoding="utf-8"))
    for item in s3.get("top_risk_tokens", []):
        if isinstance(item, (list, tuple)) and item:
            tok = item[0]
        elif isinstance(item, str):
            tok = item
        else:
            tok = item.get("token")
        if tok:
            priority.append((tok, "s3-risk", []))
    # --- top citation-tier forms ---
    s4 = json.load(open(os.path.join(EV, "s4-miss-forms.json"), encoding="utf-8"))
    forms = s4.get("forms", {}) if isinstance(s4, dict) else {}

    def cnt(v):
        n = v.get("count") if isinstance(v, dict) else v
        return n if isinstance(n, int) else 0

    ge3 = sorted(((f, cnt(v)) for f, v in forms.items() if cnt(v) >= 3),
                 key=lambda x: (-x[1], x[0]))
    eq2 = sorted((f for f, v in forms.items() if cnt(v) == 2))
    picked = [f for f, _ in ge3]
    if len(picked) < CIT_FILL:
        for f in eq2:
            if f not in set(picked):
                picked.append(f)
            if len(picked) >= CIT_FILL:
                break
    for f in picked[:CIT_FILL]:
        v = forms.get(f, {})
        rows = v.get("rows", []) if isinstance(v, dict) else []
        priority.append((f, "citation-tier", rows))
    return priority


def adjudicate(gate, an, surface, heads, ph, vmap, tok, klass, rows):
    base, ap = gate.split_accent(tok)
    rec = {"form": tok, "klass": klass, "rows": rows, "base": base,
           "claimed_placements": sorted(ap), "fetched_at": now_iso()}
    # (1) table explain + placement heads
    ex = gate.explain(tok, table=(surface, heads, ph), vmap=vmap, an=an)
    rec["table"] = {"verdict": ex.get("verdict"),
                    "placements_for_base": ex.get("table_placements_for_base"),
                    "in_heads": ex.get("in_heads"),
                    "placement_heads": ph.get(base)}
    # (2) sidecar base scan
    rec["sidecar_rows"] = [v["row"] for (b, _pk), v in vmap.items() if b == base]
    # parse context
    ps = an.parse(base) if base else []
    if ps:
        rec["parse_top"] = {"normal_form": ps[0].normal_form.lower(),
                            "tag": ps[0].tag.cyr_repr}
        rec["verb_personal_form"] = gate.unverifiable_verb(ps[0])
    lemmas, seen_l = [], set()
    for p in ps[:6]:
        nf = p.normal_form.lower()
        if nf != base and nf not in seen_l:
            seen_l.add(nf)
            lemmas.append(nf)
    rec["parse_lemmas"] = lemmas[:3]
    # (3) external citation
    wt = {"form_page": None, "lemma_page": None, "variants": [], "errors": []}
    resolved, method = False, "unresolved"
    if base and any("\u0400" <= ch <= "\u04ff" for ch in base):
        page, err = fetch_wikt(base)
        time.sleep(DELAY)
        if err:
            wt["errors"].append("form-page:%s" % err)
        elif page:
            wt["form_page"] = {"title": page["title"],
                               "url": "https://ru.wiktionary.org/wiki/" + urllib.parse.quote(page["title"])}
            variants = scan_variants(gate, page["wikitext"], base)
            if variants:
                wt["variants"] = variants
                resolved, method = True, "wiktionary-form-page"
        if not resolved:
            for lem in rec["parse_lemmas"][:2]:
                page, err = fetch_wikt(lem)
                time.sleep(DELAY)
                if err:
                    wt["errors"].append("lemma-page(%s):%s" % (lem, err))
                    continue
                if page:
                    wt["lemma_page"] = {"title": page["title"], "lemma_query": lem,
                                        "url": "https://ru.wiktionary.org/wiki/" + urllib.parse.quote(page["title"])}
                    variants = scan_variants(gate, page["wikitext"], base)
                    if variants:
                        wt["variants"] = variants
                        resolved, method = True, "wiktionary-lemma-page"
                        break
    else:
        wt["errors"].append("skipped:non-cyrillic-or-empty-base")
    rec["wiktionary"] = wt
    rec["resolved"] = resolved
    rec["method"] = method
    return rec


def write_summary(done_rows, priority):
    by_class, by_method = {}, {}
    for r in done_rows:
        c = by_class.setdefault(r["klass"], {"total": 0, "resolved": 0})
        c["total"] += 1
        c["resolved"] += 1 if r.get("resolved") else 0
        m = by_method.setdefault(r.get("method", "?"), 0)
        by_method[r.get("method", "?")] = m + 1
    cit = [r for r in done_rows if r["klass"] == "citation-tier"]
    cit_res = sum(1 for r in cit if r.get("resolved"))
    cit_priority = sum(1 for p in priority if p[1] == "citation-tier")
    resolved = sum(1 for r in done_rows if r.get("resolved"))

    # p14 correction block (placement-based; no literal marked tokens in source)
    correction = None
    p14 = next((r for r in done_rows if r["klass"] == "p14-marked" and r.get("base") == "стоит"), None)
    if p14 is not None:
        placements = set()
        for v in (p14.get("wiktionary", {}).get("variants") or []):
            placements.update(v.get("placement") or [])
        standing_attested = 4 in placements
        cost_attested = 3 in placements
        if p14.get("resolved") and standing_attested:
            text = ("P1 CLAIM REFUTED BY CITATION GATE. The P1 S4 finding called the p14 "
                    "manifest mark (base 'stoit', placement [4]) a text-mark defect because "
                    "the table's only attested reading is placement [3]. That is known "
                    "class (c): Zalizniak never prints verb personal forms as surfaces, so "
                    "the string 'stoit' carries only the COST verb headword (placement [3]); "
                    "the STANDING form (placement [4]) is a personal form the table never "
                    "prints (see check-ru-stress-paradigm.py unverifiable_verb docstring + "
                    "AUDIT-RU-STRESS-TABLE-001: this exact misreading manufactured 2 false "
                    "month-12 fix claims, both on this word). ru.wiktionary homograph page "
                    "attests both readings with sources recorded per flag. The manifest "
                    "text is CORRECT as served: no text defect, no fix card, no re-bake. "
                    "Calibration-report.md carries a dated correction appended to the "
                    "original finding (log kept visible, not rewritten).")
        else:
            text = ("P1 claim PENDING: wiktionary did not attest the standing reading "
                    "(placements seen: %s). Keep the claim unresolved; do NOT file a fix "
                    "or re-bake from a table print (verb personal form class)." % sorted(placements))
        correction = {"row": "ru.sent.cp.p14", "base": p14["base"],
                      "explain_verdict": p14.get("table", {}).get("verdict"),
                      "variants_attested": p14.get("wiktionary", {}).get("variants"),
                      "standing_attested": standing_attested,
                      "cost_attested": cost_attested,
                      "resolution": text,
                      "sources": [w.get("url") for w in (p14.get("wiktionary", {}).get("form_page"),
                                                         p14.get("wiktionary", {}).get("lemma_page")) if w]}

    s3_multi = [{"form": r["base"],
                 "variants": r.get("wiktionary", {}).get("variants")}
                for r in done_rows if r["klass"] == "s3-risk"
                and len({tuple(v.get("placement") or []) for v in (r.get("wiktionary", {}).get("variants") or [])}) > 1]

    summary = {"generated_at": now_iso(), "batch": 1,
               "priority_total": len(priority), "processed": len(done_rows),
               "resolved": resolved,
               "resolution_rate": round(resolved / len(done_rows), 3) if done_rows else None,
               "by_class": by_class, "by_method": by_method,
               "citation_tier_total_unique_forms": 1083,
               "citation_tier_priority_covered": cit_priority,
               "citation_tier_resolved_this_batch": cit_res,
               "citation_tier_backlog_after_batch": 1083 - cit_res,
               "fetch_errors": [r["form"] for r in done_rows
                                if any(e.startswith(("form-page", "lemma-page")) for e in r.get("wiktionary", {}).get("errors", []))],
               "no_attestation": [r["form"] for r in done_rows if not r.get("resolved")
                                  and not any(e.startswith(("form-page", "lemma-page")) for e in r.get("wiktionary", {}).get("errors", []))],
               "p14_correction": correction,
               "s3_multi_reading_tokens": s3_multi}
    with open(os.path.join(EV, "citations-summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: summary[k] for k in ("priority_total", "processed", "resolved",
                                              "resolution_rate", "by_class", "by_method",
                                              "citation_tier_backlog_after_batch")},
                     ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=os.path.join(EV, "citations-batch1.jsonl"))
    args = ap.parse_args()

    gate = load_gate()
    import pymorphy3
    an = pymorphy3.MorphAnalyzer()
    surface, heads, ph = gate.load_table()
    vmap = gate.load_verified()

    priority = build_priority(gate, an)
    done = set()
    done_rows = []
    if os.path.exists(args.out):
        keep = []
        for line in open(args.out, encoding="utf-8"):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("wiktionary", {}).get("errors"):
                continue  # fetch-error row: drop stale, form re-enters todo
            done.add(r["form"])
            keep.append(r)
        done_rows = keep
        tmp = args.out + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for r in keep:
                f.write(json.dumps(r, ensure_ascii=False) + chr(10))
        os.replace(tmp, args.out)
    todo = [p for p in priority if p[0] not in done]
    if args.limit:
        todo = todo[:args.limit]

    # network preflight: one real fetch before writing anything
    if todo:
        _b, _ap = gate.split_accent(todo[0][0])
        probe = _b if not _ap else "стоит"  # marked tokens probe the known homograph page
        page, err = fetch_wikt(probe)
        time.sleep(DELAY)
        if err:
            net_fail = (not err.startswith("HTTP 404")) and (
                not err.startswith("HTTP") or err.startswith("HTTP 5") or "429" in err)
            if net_fail:
                print("NETWORK FAIL (no rows written): %s" % err, file=sys.stderr)
                sys.exit(3)
        # proceed; per-form errors are recorded individually
    NL = chr(10)
    with open(args.out, "a", encoding="utf-8") as f:
        for i, (tok, klass, rows) in enumerate(todo):
            rec = adjudicate(gate, an, surface, heads, ph, vmap, tok, klass, rows)
            f.write(json.dumps(rec, ensure_ascii=False) + NL)
            f.flush()
            os.fsync(f.fileno())
            done_rows.append(rec)
            if (i + 1) % 10 == 0:
                print("... %d/%d forms" % (i + 1, len(todo)), flush=True)
    write_summary(done_rows, priority)


if __name__ == "__main__":
    main()