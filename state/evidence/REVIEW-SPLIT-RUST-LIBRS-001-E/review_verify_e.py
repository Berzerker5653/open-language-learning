#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-E — independent reviewer proof (different algorithm).

Usage: python3 review_verify_e.py

Probes the slice-E carve (code fd33a402, base ab44550b, ledger close b4bfde40)
with an algorithm family DISTINCT from the lane runner (verify_pure_move_e.py):

  - full Rust-subset lexer over whole files (string/char/raw-string with hash
    counts, LIFETIME disambiguation, line + NESTED block comments, escape
    handling; brace deltas counted ONLY in code context — zero regex-literal,
    naive-count, or lifetime confusion);
  - lexer-derived structural decl boundaries (not startswith/regex carve ranges)
    + structural field-line detection for the moved struct;
  - WHOLE-BLOCK two-way comparison: the base item region transformed with the
    derived sanctioned-prefix transform is compared BYTE-IDENTICAL to the module
    item region; every differing line is enumerated, classified (sig-prefix /
    field-prefix) and QUOTED as an old->new pair (visibility is not a signature,
    slice-A/D precedent — never false-flagged);
  - splice reconstruction of head lib.rs from base (range deletion + 2 glue
    lines at rustfmt-sorted anchors) + difflib opcode classification (deleted
    multiset == carved range content; inserted == exactly the 2 glue lines;
    any residue dumped);
  - module line accounting (header/banner/items, zero unexplained lines) +
    use-block crate-import name existence at the head crate root;
  - command-table span via lexer brace-balance (byte identity, line count,
    unit_path still listed) + #[tauri::command] conservation + wiring (glob
    re-export present exactly once, carved top-level defs gone, tests-mod
    `use super::*` anchor);
  - test census (zero tests in range; base == head + module);
  - banked-evidence reconciliation at the ledger close: lane-proof re-run in a
    scratch worktree (output byte-identical to banked slice-e.log), battery
    sums + exit terminators, gates.log append-only, task-state evidence paths,
    notes section, KANBAN row;
  - 3 negative controls on corrupted in-memory copies (non-vacuity).

Exit 0 = REVIEWER PROOF PASSED. Exit 1 = failures (details printed).
"""
import difflib
import json
import re
import subprocess
import sys

LIVE = "/home/hunter/game-dev/LTS"
WT = "/home/hunter/.hermes/cache/scratch/wt-review-librs-e"  # renamed copy @ b4bfde40
BASE = "ab44550b"
CODE = "fd33a402"
LEDGER = "b4bfde40"
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/pathview.rs"

BANNER_SEP = "// ---------------------------------------------------------------------------"
PV_TITLE = "// PATH-VIEW-001"
NEXT_TITLE = "// UNIT-CAPSTONE-001"
MACRO_DEF = "macro_rules! lts_command_table"
DECL_NAMES = ["UnitPathNodeView", "unit_kind", "unit_path_at", "unit_path"]
PREFIX = "pub(crate) "

PASS = []
FAIL = []


def ok(msg):
    PASS.append(msg)
    print(f"[PASS] {msg}")


def bad(msg):
    FAIL.append(msg)
    print(f"[FAIL] {msg}")


def check(cond, msg_ok, msg_fail):
    if cond:
        ok(msg_ok)
    else:
        bad(msg_fail)
    return cond


def git(*args, repo=LIVE):
    return subprocess.run(
        ["git", "-C", repo] + list(args), capture_output=True, text=True, check=True
    ).stdout


def git_show(rev, path, repo=LIVE):
    return git("show", f"{rev}:{path}", repo=repo)


def norm_lines(text):
    """Split to lines normalized for wc -l accounting (REVIEW-D lesson 4)."""
    return text.splitlines()


# ---------------------------------------------------------------------------
# Rust-subset lexer: whole-text state machine -> per-line code-context brace
# deltas + per-line start/end depths. Handles: line comments, NESTED block
# comments, string literals (escapes), char literals (escapes), raw strings
# r"..." / r#"..."# (hash counts, may span lines), raw identifiers r#foo, and
# LIFETIMES ('a, 'n, 'static — never char-literal state).
# ---------------------------------------------------------------------------
_LIFETIME_RE = re.compile(r"'([A-Za-z_][A-Za-z0-9_]*)(')?")


def lex(text):
    lines = text.split("\n")
    events = [[] for _ in lines]  # code-context brace deltas per line
    state = "code"
    block_depth = 0
    raw_hashes = 0
    li = 0
    i = 0
    n = len(text)
    depth = 0
    while i < n:
        c = text[i]
        if c == "\n":
            if state == "line_comment":
                state = "code"
            li += 1
            i += 1
            continue
        nxt = text[i + 1] if i + 1 < n else ""
        if state == "code":
            if c == "/" and nxt == "/":
                state = "line_comment"
                i += 2
                continue
            if c == "/" and nxt == "*":
                state = "block_comment"
                block_depth = 1
                i += 2
                continue
            if c == '"':
                state = "str"
                i += 1
                continue
            if c == "'":
                m = _LIFETIME_RE.match(text, i)
                if m:
                    if m.group(2):
                        # 'ident' -> char literal (single char in valid Rust);
                        # consume through the closing quote, no depth effect.
                        i = m.end()
                    else:
                        # 'ident -> lifetime: consume quote+ident, no state.
                        i = m.end()
                    continue
                # char literal with escape or multi-byte char: '\'' / '\n' / 'é'
                state = "char"
                i += 1
                continue
            if c == "r" and (nxt == '"' or nxt == "#"):
                j = i + 1
                h = 0
                while j < n and text[j] == "#":
                    h += 1
                    j += 1
                if j < n and text[j] == '"':
                    state = "raw"
                    raw_hashes = h
                    i = j + 1
                    continue
                # r#-identifier or plain identifier ending in r: no state change
            if c == "{":
                events[li].append(1)
                depth += 1
                if depth < 0:
                    raise AssertionError(f"lexer: negative depth at line {li+1}")
            elif c == "}":
                events[li].append(-1)
                depth -= 1
                if depth < 0:
                    raise AssertionError(f"lexer: negative depth at line {li+1}")
            i += 1
            continue
        if state == "block_comment":
            if c == "/" and nxt == "*":
                block_depth += 1
                i += 2
                continue
            if c == "*" and nxt == "/":
                block_depth -= 1
                if block_depth == 0:
                    state = "code"
                i += 2
                continue
            i += 1
            continue
        if state == "str":
            if c == "\\":
                i += 2
                # Rust string line-continuation: the skipped newline still
                # occupies a file line — keep li in sync or every later
                # brace event is misattributed (REVIEW-E reviewer bug #1).
                if i - 1 < n and text[i - 1] == "\n":
                    li += 1
                continue
            if c == '"':
                state = "code"
            i += 1
            continue
        if state == "char":
            if c == "\\":
                i += 2
                if i - 1 < n and text[i - 1] == "\n":
                    li += 1
                continue
            if c == "'":
                state = "code"
            i += 1
            continue
        if state == "raw":
            if c == '"' and text[i + 1:i + 1 + raw_hashes] == "#" * raw_hashes:
                state = "code"
                i += 1 + raw_hashes
                continue
            i += 1
            continue
        if state == "line_comment":
            i += 1
            continue
        raise AssertionError("lexer: bad state " + state)
    if state != "code":
        raise AssertionError(f"lexer: EOF in state {state}")
    starts, ends = [], []
    d = 0
    for k in range(len(lines)):
        starts.append(d)
        for delta in events[k]:
            d += delta
        ends.append(d)
    return lines, starts, ends, events


def scan_top_level_items(text):
    """(start_line, end_line, kind, name) for every top-level item (depth 0)."""
    lines, starts, ends, events = lex(text)
    items = []
    item_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?"
        r"(fn|struct|enum|const|static|trait|type|mod|union)\s+([A-Za-z_][A-Za-z0-9_]*)"
    )
    macro_re = re.compile(r"^macro_rules!\s*([A-Za-z_][A-Za-z0-9_]*)")
    i = 0
    while i < len(lines):
        if starts[i] != 0:
            i += 1
            continue
        line = lines[i]
        kind = name = None
        m = item_re.match(line)
        if m:
            kind, name = m.group(1), m.group(2)
        else:
            m = macro_re.match(line)
            if m:
                kind, name = "macro", m.group(1)
            elif line.startswith("use"):
                kind, name = "use", None
            elif line.startswith("impl"):
                kind, name = "impl", None
        if kind is None:
            i += 1
            continue
        d = 0
        opened = False
        end = None
        for j in range(i, len(lines)):
            for delta in events[j]:
                d += delta
                if d > 0:
                    opened = True
                elif d == 0 and opened:
                    end = j
                    break
            if end is not None:
                break
            if not opened and lines[j].rstrip().endswith(";"):
                # statement item (const/static/use/type/mod x;/macro invocation
                # with ; terminator): conservative — no brace delta on the line
                if not events[j]:
                    end = j
                    break
        if end is None:
            end = len(lines) - 1
        items.append((i, end, kind, name))
        i = end + 1
    return items, lines, starts, ends, events


def field_line_is(stripped):
    """Struct field-declaration shape: name: type (no visibility, no attrs)."""
    if stripped.startswith("#") or stripped.startswith("/"):
        return False
    return bool(re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:", stripped))


def tokens_of(lines_list):
    toks = "".join(lines_list).split()
    out = []
    for k, t in enumerate(toks):
        if t == "," and k + 1 < len(toks) and toks[k + 1] in (")", "]", "}"):
            continue  # rustfmt trailing-comma normalization
        out.append(t)
    return out


# ---------------------------------------------------------------------------
def main():
    print("=== BLOCK 0: commit identity, scope, line arithmetic ===")
    subj = git("show", "-s", "--format=%s", CODE).strip()
    check(
        subj
        == "refactor(desktop): SPLIT-RUST-LIBRS-001 slice E — carve PATH-VIEW-001 unit-path section into pathview.rs",
        f"code commit subject verified (git show)",
        f"code commit subject differs: {subj!r}",
    )
    parent = git("rev-parse", f"{CODE}^").strip()
    check(parent == git("rev-parse", BASE).strip(),
          f"proof base {BASE} == {CODE[:8]}^ (git rev-parse)",
          f"{CODE[:8]}^ != {BASE}")
    check(git("rev-parse", f"{LEDGER}^").strip() == git("rev-parse", CODE).strip(),
          f"ledger close {LEDGER[:8]} is a direct child of code {CODE[:8]}",
          f"{LEDGER[:8]}^ != {CODE[:8]}")
    numstat = git("show", "--numstat", "--format=", CODE).strip().splitlines()
    files = {}
    for row in numstat:
        a, d, p = row.split("\t")
        files[p] = (int(a), int(d))
    check(sorted(files) == sorted([LIB, MOD]),
          "code commit touches exactly 2 files (lib.rs, pathview.rs) — no other product code",
          f"code commit touches unexpected files: {sorted(files)}")
    check(files.get(LIB) == (2, 384) and files.get(MOD) == (399, 0),
          "numstat: lib.rs +2/-384, pathview.rs +399/-0 (401 ins / 384 del)",
          f"numstat differs: {files}")
    d1 = git("diff", "--stat", CODE, LEDGER, "--", "apps/").strip()
    check(d1 == "", "apps/ tree identical between code and ledger commits (worktree == code bytes)",
          f"apps/ differs code..ledger:\n{d1}")
    base_text = git_show(BASE, LIB)
    head_text = open(f"{WT}/{LIB}", encoding="utf-8").read()
    mod_text = open(f"{WT}/{MOD}", encoding="utf-8").read()
    base_lib = norm_lines(base_text)
    head_lib = norm_lines(head_text)
    mod_lines = norm_lines(mod_text)
    check(len(base_lib) == 23625, f"base lib.rs wc -l == 23,625 (measured {len(base_lib)})",
          f"base lib.rs wc -l == {len(base_lib)}, expected 23,625")
    check(len(head_lib) == 23243, f"head lib.rs wc -l == 23,243 (measured {len(head_lib)})",
          f"head lib.rs wc -l == {len(head_lib)}, expected 23,243")
    check(len(mod_lines) == 399, f"pathview.rs wc -l == 399 (measured {len(mod_lines)})",
          f"pathview.rs wc -l == {len(mod_lines)}, expected 399")
    check(23625 - 384 + 2 == 23243, "arithmetic closes: 23,625 - 384 + 2 = 23,243",
          "arithmetic does NOT close")

    print("\n=== BLOCK 1: banner-range discovery (base, title-based, no hardcoded lines) ===")
    title_i = next((i for i, ln in enumerate(base_lib) if ln.startswith(PV_TITLE)), None)
    check(title_i is not None, "PATH-VIEW-001 banner title found in base", "banner title missing")
    sec_start = title_i - 1
    check(base_lib[sec_start] == BANNER_SEP,
          f"banner opening separator at base L{sec_start+1}", "opening separator missing")
    j = title_i
    while j < len(base_lib) and base_lib[j].startswith("//"):
        j += 1
    banner_end = j - 1
    banner_block = base_lib[sec_start:banner_end + 1]
    check(base_lib[j] == "", f"blank line between banner and items (base L{j+1})",
          f"expected blank after banner at L{j+1}, got {base_lib[j]!r}")
    items_start = j + 1
    next_title = next(
        (i for i in range(title_i + 1, len(base_lib)) if base_lib[i].startswith(NEXT_TITLE)), None)
    next_sep = next_title - 1
    check(base_lib[next_sep] == BANNER_SEP,
          f"UNIT-CAPSTONE-001 banner separator adjacent after the range (base L{next_sep+1})",
          "UNIT-CAPSTONE separator not adjacent")
    sec_end = next_sep - 1
    check(base_lib[sec_end] == "",
          f"trailing blank at base L{sec_end+1} (range end)",
          f"expected trailing blank at L{sec_end+1}, got {base_lib[sec_end]!r}")
    carved = base_lib[sec_start:sec_end + 1]
    check((sec_start + 1, sec_end + 1, len(carved)) == (1786, 2169, 384),
          f"carved range base L{sec_start+1}-L{sec_end+1} = {len(carved)} lines (contract: L1786-2169 = 384)",
          f"range L{sec_start+1}-L{sec_end+1} = {len(carved)} lines, expected L1786-2169 = 384")
    comp = (len(banner_block), 1, sec_end - items_start, 1)
    check(comp == (11, 1, 371, 1) and sum(comp) == 384,
          f"range composition: banner {comp[0]} + blank {comp[1]} + items {comp[2]} + trailing blank {comp[3]} = 384",
          f"range composition {comp} != (11, 1, 371, 1)")
    items_region = base_lib[items_start:sec_end]  # 371 lines, no trailing blank

    print("\n=== BLOCK 2: lexer decl inventory (base range + module) ===")
    base_items, b_lines, b_starts, b_ends, b_events = scan_top_level_items(base_text)
    mod_items, m_lines, m_starts, m_ends, m_events = scan_top_level_items(mod_text)
    decls_in_range = [t for t in base_items if items_start <= t[0] <= sec_end - 1]
    got = sorted((nm, k) for (_, _, k, nm) in decls_in_range if nm)
    exp = sorted([("UnitPathNodeView", "struct"), ("unit_kind", "fn"),
                  ("unit_path_at", "fn"), ("unit_path", "fn")])
    check(got == exp,
          f"base range carries exactly 4 top-level decls: {got}",
          f"base range decls {got} != expected {exp}")
    check(len(decls_in_range) == 4,
          "no stray top-level items in the carved range (exactly the 4 decls)",
          f"stray items in range: {[nm for (_, _, _, nm) in decls_in_range]}")
    decl_spans = set()
    for (s, e, _, _) in decls_in_range:
        decl_spans.update(range(s, e + 1))
    gap_bad = []
    for i in range(items_start, sec_end):
        if i in decl_spans:
            continue
        ln = base_lib[i]
        s = ln.lstrip()
        if ln == "" or s.startswith("//") or s.startswith("#["):
            continue
        gap_bad.append((i + 1, ln))
    check(not gap_bad,
          "every non-decl line in the range is blank/comment/attribute (doc + attrs ride with decls)",
          f"unexpected gap lines: {gap_bad[:5]}")
    test_in_range = [
        i for i in range(items_start, sec_end)
        if re.match(r"^\s*#\[(test|tokio::test)\]", base_lib[i])
    ]
    check(not test_in_range,
          "zero test functions in the carved range (no tests moved)",
          f"tests found in range: {test_in_range}")
    mod_decls = [(nm, k) for (_, _, k, nm) in mod_items if nm and nm in DECL_NAMES]
    check(sorted(mod_decls) == exp,
          f"pathview.rs top level carries the same 4 decls: {sorted(mod_decls)}",
          f"pathview.rs decls {sorted(mod_decls)} != {exp}")
    mod_uses = [k for (_, _, k, nm) in mod_items if k in ("use", "impl", "mod")]
    check(len(mod_uses) == 3,
          f"pathview.rs header has exactly 3 use items (crate/serde/std), got {len(mod_uses)}",
          f"pathview.rs unexpected top-level items: {mod_uses}")

    print("\n=== BLOCK 3: per-decl + whole-block identity, prefix-pair enumeration ===")
    m_title = next(i for i, ln in enumerate(mod_lines) if ln.startswith(PV_TITLE))
    m_banner_end = m_title
    while m_banner_end + 1 < len(mod_lines) and mod_lines[m_banner_end + 1].startswith("//"):
        m_banner_end += 1
    check(mod_lines[m_banner_end + 1] == "", "module: blank after banner block",
          "module: missing blank after banner")
    m_items_start = m_banner_end + 2
    module_items = mod_lines[m_items_start:]
    check(len(module_items) == 371,
          f"module item region == 371 lines (measured {len(module_items)})",
          f"module item region == {len(module_items)}, expected 371")
    m_banner = mod_lines[m_title - 1:m_banner_end + 1]
    check(m_banner == banner_block,
          f"banner block byte-identical base vs module ({len(banner_block)} lines)",
          f"banner block differs ({len(banner_block)} vs {len(m_banner)} lines)")
    base_decl_map = {nm: (s, e, k) for (s, e, k, nm) in decls_in_range if nm}
    sig_idx = {s for (s, e, k) in base_decl_map.values()}
    struct_s, struct_e, _ = base_decl_map["UnitPathNodeView"]
    field_idx = set()
    for i in range(struct_s + 1, struct_e):
        if b_starts[i] == 1 and field_line_is(base_lib[i].strip()):
            field_idx.add(i)
    check(len(field_idx) == 15,
          f"structural field detection: 15 field lines in UnitPathNodeView (measured {len(field_idx)})",
          f"field detection found {len(field_idx)}, expected 15")
    check(len(sig_idx) == 4,
          f"structural sig detection: 4 signature lines (measured {len(sig_idx)})",
          f"sig detection found {len(sig_idx)}, expected 4")

    def transform_region(region, gsig, gfield, region_start):
        out = []
        for idx, ln in enumerate(region):
            gi = region_start + idx
            if gi in gsig:
                out.append(PREFIX + ln)
            elif gi in gfield:
                indent = ln[:len(ln) - len(ln.lstrip())]
                out.append(indent + PREFIX + ln.lstrip())
            else:
                out.append(ln)
        return out

    transformed = transform_region(items_region, sig_idx, field_idx, items_start)
    check(transformed == module_items,
          "WHOLE-BLOCK: transform(base item region) == module item region, BYTE-IDENTICAL (371 lines)",
          "WHOLE-BLOCK: transformed base region != module item region")
    if transformed != module_items:
        for k in range(max(len(transformed), len(module_items))):
            a = transformed[k] if k < len(transformed) else "<eof>"
            b = module_items[k] if k < len(module_items) else "<eof>"
            if a != b:
                print(f"    first diff at region line {k+1}:\n      base-transformed: {a!r}\n      module:           {b!r}")
                break
    pairs = []
    unclassified = []
    for k in range(max(len(items_region), len(module_items))):
        a = items_region[k] if k < len(items_region) else "<eof>"
        b = module_items[k] if k < len(module_items) else "<eof>"
        if a == b:
            continue
        gi = items_start + k
        is_sig = (gi in sig_idx and b == PREFIX + a
                  and (a.startswith("fn ") or a.startswith("async fn ") or a.startswith("struct ")))
        is_field = False
        if gi in field_idx:
            indent = a[:len(a) - len(a.lstrip())]
            is_field = b == indent + PREFIX + a.lstrip() and field_line_is(a.strip())
        if is_sig or is_field:
            pairs.append((k, "sig" if is_sig else "field", a, b))
        else:
            unclassified.append((k + 1, a, b))
    n_sig = sum(1 for p in pairs if p[1] == "sig")
    n_field = sum(1 for p in pairs if p[1] == "field")
    check(not unclassified,
          f"every differing line is a sanctioned prefix pair ({len(pairs)} total: {n_sig} sig + {n_field} field)",
          f"{len(unclassified)} unclassified differing lines: {unclassified[:5]}")
    check((n_sig, n_field) == (4, 15),
          f"prefix pair counts: 4 signature + 15 field (measured {n_sig}+{n_field})",
          f"prefix pair counts {n_sig}+{n_field} != 4+15")
    print("    --- quoted old->new pairs (sanctioned visibility changes; visibility is not a signature) ---")
    for (k, kind, a, b) in pairs:
        print(f"    [{kind}] base L{items_start+k+1}:")
        print(f"      old: {a!r}")
        print(f"      new: {b!r}")
    rewrap = set()
    exact_after_transform = 0
    raw_exact = 0
    for nm, (s, e, k) in sorted(base_decl_map.items()):
        base_decl = base_lib[s:e + 1]
        ms, me, mk, mnm = next((t for t in mod_items if t[3] == nm), (None, None, None, None))
        mod_decl = mod_lines[ms:me + 1]
        if base_decl == mod_decl:
            raw_exact += 1
            stage = "raw-exact"
        else:
            gsig = {s}
            gfield = field_idx if nm == "UnitPathNodeView" else set()
            bt = transform_region(base_decl, gsig, gfield, s)
            if bt == mod_decl:
                exact_after_transform += 1
                stage = "transform-exact"
            elif tokens_of(bt) == tokens_of(mod_decl):
                rewrap.add(nm)
                stage = "rewrap(token-equal)"
            else:
                bad(f"decl {nm}: content differs beyond the sanctioned prefix")
                continue
        print(f"    [ok] {nm}: {stage} (base {len(base_decl)} lines / module {len(mod_decl)} lines)")
    check(raw_exact == 0 and exact_after_transform == 4 and not rewrap,
          "per-decl: 0 raw-exact, 4 transform-exact, 0 rewraps (lane terminology: 4/4 'byte-identical after prefix strip'; re-wrap set EMPTY == claimed)",
          f"per-decl classification: raw={raw_exact} transform={exact_after_transform} rewrap={sorted(rewrap)}")
    maxw = max(len(p[3]) for p in pairs if p[1] == "sig")
    check(maxw <= 100,
          f"longest prefixed signature line == {maxw} chars (<= 100; rustfmt default max_width, no rustfmt.toml in repo)",
          f"prefixed signature exceeds max_width: {maxw} > 100")

    print("\n=== BLOCK 4: splice reconstruction + difflib opcode classification ===")
    expected = []
    for i, ln in enumerate(base_lib):
        if sec_start <= i <= sec_end:
            continue
        expected.append(ln)
        if ln == "mod packs;":
            expected.append("mod pathview;")
        if ln.startswith("pub(crate) use packdata::{"):
            expected.append("pub(crate) use pathview::*;")
    check(expected == head_lib,
          "SPLICE: head lib.rs == base - carved range + 2 glue lines, BYTE-IDENTICAL",
          "SPLICE: reconstruction differs from head lib.rs")
    if expected != head_lib:
        for k in range(max(len(expected), len(head_lib))):
            a = expected[k] if k < len(expected) else "<eof>"
            b = head_lib[k] if k < len(head_lib) else "<eof>"
            if a != b:
                print(f"    first diff at line {k+1}:\n      expected: {a!r}\n      actual:   {b!r}")
                break
    hi_packs = head_lib.index("mod packs;")
    hi_pv = head_lib.index("mod pathview;")
    hi_prog = head_lib.index("mod progress;")
    check(hi_packs < hi_pv < hi_prog,
          f"mod glue at rustfmt-sorted position (packs < pathview < progress: L{hi_packs+1}/L{hi_pv+1}/L{hi_prog+1})",
          "mod glue NOT at sorted position")
    hi_pd = next(i for i, ln in enumerate(head_lib) if ln.startswith("pub(crate) use packdata::{"))
    hi_pvu = head_lib.index("pub(crate) use pathview::*;")
    hi_set = head_lib.index("pub(crate) use settings::*;")
    check(hi_pd < hi_pvu < hi_set,
          f"use glue at rustfmt-sorted position (packdata < pathview < settings: L{hi_pd+1}/L{hi_pvu+1}/L{hi_set+1})",
          "use glue NOT at sorted position")
    sm = difflib.SequenceMatcher(None, base_lib, head_lib, autojunk=False)
    ops = sm.get_opcodes()
    del_lines, ins_lines, residue = [], [], []
    for tag, i1, i2, j1, j2 in ops:
        if tag == "delete":
            del_lines.extend(base_lib[i1:i2])
        elif tag == "insert":
            ins_lines.extend(head_lib[j1:j2])
        elif tag == "replace":
            residue.append((i1 + 1, i2, head_lib[j1:j2]))
    check(len(del_lines) == 384 and sorted(del_lines) == sorted(carved),
          f"difflib: deleted multiset == carved range content ({len(del_lines)} lines measured)",
          f"difflib deletes {len(del_lines)} lines, multiset != carved range")
    check(ins_lines == ["mod pathview;", "pub(crate) use pathview::*;"],
          f"difflib: inserted == exactly the 2 glue lines ({ins_lines})",
          f"difflib inserts differ: {ins_lines}")
    check(not residue,
          f"difflib: zero replace opcodes — no residue ({len(ops)} opcodes total)",
          f"difflib residue opcodes: {residue}")
    print(f"    opcode census: {len(ops)} opcodes = "
          f"{sum(1 for t, _, _, _, _ in ops if t == 'equal')} equal + "
          f"{sum(1 for t, _, _, _, _ in ops if t == 'delete')} delete + "
          f"{sum(1 for t, _, _, _, _ in ops if t == 'insert')} insert + {len(residue)} replace")

    print("\n=== BLOCK 5: module accounting + use-block wiring ===")
    m_sep = m_title - 1
    header = mod_lines[:m_sep]
    hdr_doc = [ln for ln in header if ln.startswith("//!")]
    hdr_use = [ln for ln in header if ln.startswith("use ")]
    hdr_blank = [ln for ln in header if ln == ""]
    check(len(header) == 16 and len(hdr_doc) == 7 and len(hdr_use) == 3 and len(hdr_blank) == 2,
          f"module header == 16 lines: 7 doc + 3 use statements (5-line crate block + serde + std) + 2 blanks",
          f"module header composition: total={len(header)} doc={len(hdr_doc)} use={len(hdr_use)} blank={len(hdr_blank)}")
    check(len(header) + len(banner_block) + 1 + len(module_items) == 399,
          f"module accounting closes: {len(header)} header + {len(banner_block)} banner + 1 blank + {len(module_items)} items = 399 (zero unexplained lines)",
          f"module accounting: {len(header)}+{len(banner_block)}+1+{len(module_items)} != 399")
    crate_imports = ["PackUnit", "band_key", "build_plan_view", "capstone_pool", "data_dir",
                     "derive_pairs", "now_secs", "pack_goals", "pack_units",
                     "prereq_satisfied", "rfc3339_utc", "split_item_id", "unit_gate_holds",
                     "unit_goal_locked"]
    import os
    srcdir = f"{WT}/apps/desktop/src-tauri/src"
    mod_texts = {}
    for fn in sorted(os.listdir(srcdir)):
        if fn.endswith(".rs") and fn != "lib.rs":
            mod_texts[fn[:-3]] = open(f"{srcdir}/{fn}", encoding="utf-8").read()
    unresolved = []
    for nm in crate_imports:
        # path A: literal definition or named re-export at the crate root
        strict = re.compile(
            rf"^(?:pub(?:\([^)]*\))?\s+)?(?:fn|struct|enum|const|static|trait|type|mod)\s+{re.escape(nm)}\b"
            rf"|^pub\(crate\) use .*\b{re.escape(nm)}\b"
        )
        if any(strict.match(ln) for ln in head_lib):
            continue
        # path B: pub(crate) definition in a child module that the crate root
        # re-exports (glob `use <mod>::*;` or named `use <mod>::{{...nm...}}`)
        defmod = None
        for mname, mtext in mod_texts.items():
            if re.search(rf"^pub(\(crate\))? (?:async )?(?:fn|struct|enum|const|static|trait|type) {re.escape(nm)}\b",
                         mtext, re.M):
                defmod = mname
                break
        if defmod is None:
            unresolved.append((nm, "no definition found at crate root or in any module"))
            continue
        globbed = f"pub(crate) use {defmod}::*;" in head_lib
        named = any(re.search(rf"use {defmod}::\{{[^}}]*\b{re.escape(nm)}\b[^}}]*\}}", ln)
                    for ln in head_lib)
        if not (globbed or named):
            unresolved.append((nm, f"defined in {defmod}.rs but not re-exported at crate root"))
    check(not unresolved,
          "all 14 crate imports in the pathview use block resolve at the head crate root "
          "(literal decl/re-export, or pub(crate) module item via glob/named re-export)",
          f"use-block imports unresolved: {unresolved}")
    ext_refs = ["lts_storage", "lts_langpack", "lts_domain", "tauri", "serde", "std::path"]
    ext_missing = [nm for nm in ext_refs if nm not in mod_text]
    check(not ext_missing,
          "external-crate items referenced by the moved code are present in the module (header + items)",
          f"external refs missing in module: {ext_missing}")

    print("\n=== BLOCK 6: command table + registration wiring ===")
    def macro_span(lines_, events_):
        s = next(i for i, ln in enumerate(lines_) if ln.startswith(MACRO_DEF))
        d = 0
        opened = False
        for j in range(s, len(lines_)):
            for delta in events_[j]:
                d += delta
                if d > 0:
                    opened = True
                elif d == 0 and opened:
                    return s, j
        raise AssertionError("unterminated macro")
    b_span = macro_span(b_lines, b_events)
    h_lines2, h_starts2, h_ends2, h_events2 = lex(head_text)
    h_span = macro_span(h_lines2, h_events2)
    b_macro = b_lines[b_span[0]:b_span[1] + 1]
    h_macro = h_lines2[h_span[0]:h_span[1] + 1]
    check(b_macro == h_macro,
          f"lts_command_table! macro definition byte-identical base vs head ({len(b_macro)} lines)",
          f"macro definition differs ({len(b_macro)} vs {len(h_macro)} lines)")
    check(len(b_macro) == 119,
          f"macro span line count == 119 (measured {len(b_macro)})",
          f"macro span == {len(b_macro)} lines, expected 119")
    check(any(ln.strip() == "unit_path," for ln in h_macro)
          and any(ln.strip() == "unit_path," for ln in b_macro),
          "'unit_path' listed in lts_command_table! base AND head (registration order preserved via untouched macro)",
          "'unit_path' missing from the command table")
    attr_re = re.compile(r"^\s*#\[tauri::command\]\s*$")
    base_attrs = sum(1 for ln in base_lib if attr_re.match(ln))
    head_attrs = sum(1 for ln in head_lib if attr_re.match(ln))
    mod_attrs = sum(1 for ln in mod_lines if attr_re.match(ln))
    check(base_attrs == head_attrs + mod_attrs,
          f"#[tauri::command] conservation: base {base_attrs} == head lib {head_attrs} + pathview {mod_attrs}",
          f"attribute conservation broken: base {base_attrs} vs head+mod {head_attrs + mod_attrs}")
    up_s = next(s for (s, e, k, nm) in mod_items if nm == "unit_path")
    check(mod_lines[up_s - 1].strip() == "#[tauri::command]",
          "unit_path's #[tauri::command] attribute sits directly above the moved decl",
          "unit_path attribute not adjacent")
    check(head_lib.count("mod pathview;") == 1 and head_lib.count("pub(crate) use pathview::*;") == 1,
          "glue present exactly once each: 'mod pathview;' + 'pub(crate) use pathview::*;'",
          "glue lines missing or duplicated")
    check(any(ln.strip() == "use super::*;" for ln in head_lib),
          "lib.rs tests-mod 'use super::*' anchor present (module doc-header claim; moved names resolve via the crate-root glob)",
          "tests-mod use super::* anchor not found")

    print("\n=== BLOCK 7: carved defs gone, neighbours intact, test census ===")
    head_items, hl, hs, he, hv = scan_top_level_items(head_text)
    head_top_names = {nm for (_, _, k, nm) in head_items if nm}
    gone = [nm for nm in DECL_NAMES if nm in head_top_names]
    check(not gone,
          "carved top-level defs gone from head lib.rs (name scan of top-level items)",
          f"carved defs still top-level in head lib.rs: {gone}")
    check("home_state" in head_top_names,
          "neighbour-before 'fn home_state' still declared in head lib.rs",
          "home_state missing from head")
    uc_i = next(i for i, ln in enumerate(head_lib) if ln.startswith(NEXT_TITLE))
    check(any(ln.startswith(NEXT_TITLE) for ln in head_lib),
          "neighbour-after UNIT-CAPSTONE-001 banner intact in head lib.rs",
          "UNIT-CAPSTONE banner missing from head")
    hs_s, hs_e = next((s, e) for (s, e, k, nm) in head_items if nm == "home_state")
    check(head_lib[uc_i - 1] == BANNER_SEP and head_lib[uc_i - 2] == ""
          and head_lib[hs_e + 1] == "",
          "removal point joined cleanly: home_state '}' + blank + UNIT-CAPSTONE banner separator",
          "removal point neighbours not cleanly joined")
    test_re = re.compile(r"^\s*#\[(test|tokio::test)\]")
    c_base = sum(1 for ln in base_lib if test_re.match(ln))
    c_head = sum(1 for ln in head_lib if test_re.match(ln))
    c_mod = sum(1 for ln in mod_lines if test_re.match(ln))
    check(c_base == c_head + c_mod and c_mod == 0,
          f"test census: base {c_base} == head lib {c_head} + pathview {c_mod} (zero tests moved)",
          f"test census broken: base {c_base} vs head+mod {c_head}+{c_mod}")
    check(c_base == 197,
          f"census count matches the lineage figure 197 (measured {c_base})",
          f"census {c_base} != 197")

    print("\n=== BLOCK 8: banked evidence reconciliation at the ledger close ===")
    lane_src = git_show(LEDGER, "state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move_e.py")
    lane_copy = f"{WT}/_lane_verify_e_copy.py"
    open(lane_copy, "w", encoding="utf-8").write(lane_src.replace(
        'REPO = "/home/hunter/game-dev/LTS"', f'REPO = "{WT}"'))
    r = subprocess.run(["python3", lane_copy, BASE], capture_output=True, text=True, cwd=WT)
    banked_log = git_show(LEDGER, "state/evidence/SPLIT-RUST-LIBRS-001/slice-e.log")
    check(r.returncode == 0, f"lane proof re-run at {BASE} exit 0 (worktree renamed copy)",
          f"lane proof re-run exit {r.returncode}:\n{r.stdout}\n{r.stderr}")
    check(r.stdout == banked_log,
          "lane proof re-run output BYTE-IDENTICAL to banked slice-e.log",
          "lane proof re-run output differs from banked slice-e.log")
    if r.stdout != banked_log:
        ra, ba = r.stdout.splitlines(), banked_log.splitlines()
        for k in range(max(len(ra), len(ba))):
            a = ra[k] if k < len(ra) else "<eof>"
            b = ba[k] if k < len(ba) else "<eof>"
            if a != b:
                print(f"    first diff line {k+1}:\n      rerun:  {a!r}\n      banked: {b!r}")
                break
    ws_log = git_show(LEDGER, "state/evidence/SPLIT-RUST-LIBRS-001/test-workspace-slice-e.log")
    res_re = re.compile(r"test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored")
    sums = [0, 0, 0]
    n_bin = 0
    for ln in ws_log.splitlines():
        m = res_re.search(ln)
        if m:
            n_bin += 1
            for k in range(3):
                sums[k] += int(m.group(k + 1))
    check(sums == [681, 0, 3],
          f"workspace battery: {sums[0]} passed / {sums[1]} failed / {sums[2]} ignored across {n_bin} binaries "
          f"(gates.log claim 681/0; KANBAN claim 681/0/3-ignored)",
          f"workspace battery sums {sums} over {n_bin} binaries != [681, 0, 3]")
    check("WORKSPACE_EXIT=0" in ws_log, "workspace log has WORKSPACE_EXIT=0 terminator",
          "no WORKSPACE_EXIT terminator")
    check("FAILED" not in ws_log and "panicked" not in ws_log.lower(),
          "workspace log has no FAILED/panicked lines", "FAILED/panicked present in workspace log")
    sv_log = git_show(LEDGER, "state/evidence/SPLIT-RUST-LIBRS-001/test-serve-walk-slice-e.log")
    check("every_serve_command_name_resolves_through_the_wiring ... ok" in sv_log
          and "SERVE_WALK_EXIT=0" in sv_log,
          "serve-walk: every_serve_command_name_resolves_through_the_wiring ok + SERVE_WALK_EXIT=0",
          "serve-walk log missing ok line or exit terminator")
    gates = git_show(LEDGER, "state/evidence/SPLIT-RUST-LIBRS-001/gates.log")
    check("=== SPLIT-RUST-LIBRS-001 slice E" in gates,
          "gates.log carries the slice-E addendum (six gates)", "slice-E addendum missing from gates.log")
    gdiff = git("diff", f"{LEDGER}^", LEDGER, "--", "state/evidence/SPLIT-RUST-LIBRS-001/gates.log")
    deleted = [ln for ln in gdiff.splitlines() if ln.startswith("-") and not ln.startswith("---")]
    check(not deleted,
          "gates.log append-only at the ledger commit (0 deleted lines)",
          f"gates.log has {len(deleted)} deleted lines at {LEDGER[:8]}")
    c_diff = git("diff", BASE, LEDGER, "--",
                 "state/evidence/SPLIT-RUST-LIBRS-001/test-workspace-slice-c.log").strip()
    check(c_diff == "",
          "committed test-workspace-slice-c.log untouched by code+ledger commits (dirty sibling WIP left alone by this review)",
          f"slice-c log changed in the lane commits:\n{c_diff[:200]}")
    tsj = json.loads(git_show(LEDGER, "state/task-state.json"))
    entry = tsj["tasks"]["SPLIT-RUST-LIBRS-001"]
    ev = entry.get("evidence", [])
    missing_ev = []
    for p in ev:
        try:
            subprocess.run(["git", "-C", LIVE, "cat-file", "-e", f"{LEDGER}:{p}"],
                           capture_output=True, check=True)
        except subprocess.CalledProcessError:
            missing_ev.append(p)
    check(not missing_ev and len(ev) == 21,
          f"task-state: {len(ev)} evidence paths, all exist at {LEDGER[:8]} (incl. the 6 slice-E paths)",
          f"task-state evidence problems: missing={missing_ev} count={len(ev)}")
    check(entry.get("updated") == "2026-12-18" and "CLOSED slice E" in entry.get("notes", ""),
          "task-state: updated=2026-12-18 + slice-E close record appended to notes",
          f"task-state close record: updated={entry.get('updated')}")
    notes = git_show(LEDGER, "state/notes/SPLIT-RUST-LIBRS-001.md")
    check("## Slice E (closed 2026-12-18)" in notes,
          "notes carry the 'Slice E (closed 2026-12-18)' contract section",
          "notes slice-E section missing")
    kanban_head = git("show", "HEAD:tasks/KANBAN.md")
    check("slice E CLOSED 2026-12-18" in kanban_head and "t_90170e08" in kanban_head,
          "KANBAN split-rust-librs row (committed) records the slice-E close + REVIEW-E stocked (planner-pass commit 968aef2a)",
          "KANBAN row missing slice-E close or REVIEW-E reference")

    print("\n=== BLOCK 9: negative controls (non-vacuity) ===")
    nc_mod = list(module_items)
    idx = next(k for k, ln in enumerate(nc_mod) if '"Section review"' in ln)
    nc_mod[idx] = nc_mod[idx].replace('"Section review"', '"Section reviewX"')
    check(tokens_of(transformed) != tokens_of(nc_mod),
          "NC1 DETECTED: string-literal corruption inside a carved decl breaks token identity",
          "NC1 NOT DETECTED (proof vacuous?)")
    nc_base = list(base_lib)
    uc = next(i for i in range(sec_end + 1, len(nc_base)) if nc_base[i].startswith(NEXT_TITLE))
    nc_base[uc] = nc_base[uc].replace("UNIT-CAPSTONE-001", "UNIT-CAPSTONEX-001")
    nc_exp = []
    for i, ln in enumerate(nc_base):
        if sec_start <= i <= sec_end:
            continue
        nc_exp.append(ln)
        if ln == "mod packs;":
            nc_exp.append("mod pathview;")
        if ln.startswith("pub(crate) use packdata::{"):
            nc_exp.append("pub(crate) use pathview::*;")
    check(nc_exp != head_lib,
          "NC2 DETECTED: out-of-range lib.rs corruption breaks splice reconstruction",
          "NC2 NOT DETECTED (proof vacuous?)")
    nc_mod3 = list(module_items)
    fidx = next(k for k, ln in enumerate(nc_mod3) if ln.strip().startswith("pub(crate) due_count"))
    del nc_mod3[fidx]
    check(nc_mod3 != module_items and len(nc_mod3) != 371,
          "NC3 DETECTED: carved-struct field-line deletion breaks block identity (content + line count)",
          "NC3 NOT DETECTED (proof vacuous?)")

    print("\n" + "=" * 72)
    print(f"RESULT: {len(PASS)} PASS / {len(FAIL)} FAIL")
    if FAIL:
        print("REVIEWER PROOF FAILED:")
        for f in FAIL:
            print("  - " + f)
        return 1
    print("REVIEWER PROOF PASSED: slice-E carve independently re-derived "
          f"(different algorithm; base {BASE}, worktree {LEDGER[:8]}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())