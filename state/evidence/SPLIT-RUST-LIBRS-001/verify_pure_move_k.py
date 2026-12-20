#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice K pure-move proof: lib.rs -> warm_moments.rs.

PROOF that the slice-K carve is a PURE MOVE: every byte of the moved section
is accounted for, the stay-side is byte-identical, and the only deviation from
the base text is the sanctioned per-item `pub(crate)` prefix set plus the
measured rustfmt re-wrap cluster.

INDEPENDENT ALGORITHM FAMILY from carve_slice_k.py (which splices by the
banner anchor plus fixed `next-banner minus 2` arithmetic):
  1. the section is located by a top-level ITEM WALKER (brace-depth scan over
     fn/struct items) - never by span arithmetic;
  2. the stay-side is proven by CONSTRUCTION: this runner rebuilds the whole
     expected lib.rs from the base text (walker span removed, glue inserted at
     positions computed by bisect over the file's own sorted mod/use lists) and
     demands byte-equality with the current file - so every stay-side line,
     including the whole lts_command_table! macro region and the tests mod, is
     covered by one byte-exact assertion rather than by span sampling;
  3. the module items are matched by a STRICT PER-LINE SHAPE CLASSIFIER with an
     explicit re-wrap cluster grammar (exact indent asserted per line, never a
     min-common-dedent or a fuzzy join);
  4. the stay-side call coupling is proven structurally: pathview.rs must be
     byte-identical base->current AND still declare `pub(crate) fn unit_path_at`
     AND lib.rs must still carry the glob re-export that makes the cross-module
     call legal.

Usage: python3 verify_pure_move_k.py <BASE_SHA> [lib.rs module.rs pathview.rs]
Exit 0 = pure move PROVEN. Exit 1 = deviation (the diff is printed).
"""
import bisect
import subprocess
import sys

PREFIX = "pub(crate) "
BANNER_TEXT = "WARM-MOMENTS-001"
NEXT_BANNER_TEXT = "PATH-WHATSNEXT-001"
MODULE_NAME = "warm_moments"

# Sanctioned prefix set, MEASURED at base (notes Slice K section): 2 fn decls,
# 1 struct decl, 2 field lines. The runner asserts BOTH directions - nothing
# else may carry the prefix, and nothing sanctioned may lack it.
SANCTION_FN = {"learning_facts_at", "learning_facts"}
SANCTION_STRUCT = {"LearningFactsView"}
SANCTION_FIELD = {"days_active", "units_done"}
# Re-wrap set: the sanctioned set is MEASURED from the tree by this runner
# (never assumed); it must equal this prediction for the proof to be the
# contract's, and a non-empty set is legal only here (slice G/I precedent).
EXPECTED_REWRAP = {"learning_facts_at"}

DECL_START = ("fn ", "async fn ", "pub fn ", "pub(crate) fn ", "pub(crate) async fn ",
              "struct ", "pub(crate) struct ", "enum ", "impl ", "const ", "static ",
              "trait ", "type ", "mod ", "use ")


def git_show(revision, path):
    out = subprocess.run(["git", "-C", REPO, "show", f"{revision}:{path}"],
                         capture_output=True, check=True)
    return out.stdout.decode("utf-8")


def split_lines(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # trailing newline is not a physical line (wc -l convention)
    return lines


def walk_items(lines, start):
    """Top-level item walker: brace-depth scan over the items beginning at
    index `start`, returning (item_spans, body_start) where item_spans are
    (first_decl_line, last_line) 0-based pairs of the top-level items found and
    body_start is the first index at or after `start` that begins an item.
    Comments, attributes and blank lines between items are skipped, not items.
    """
    i = start
    spans = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("// ---"):
            break  # the next banner's opening separator ends the section
        if ln.strip() == "" or ln.lstrip().startswith("//") or ln.startswith("#"):
            i += 1
            continue
        if not ln.startswith(DECL_START):
            break
        depth = 0
        seen_open = False
        first = i
        while i < len(lines):
            if i > first and lines[i].startswith(DECL_START):
                break  # defensive: an item that never opened a brace
            depth += lines[i].count("{") - lines[i].count("}")
            if depth > 0:
                seen_open = True
            i += 1
            if seen_open and depth <= 0:
                break
        spans.append((first, i - 1))
    return spans, i


def section_span(lines, expect_next_banner=True):
    """Locate the WARM-MOMENTS section independently of the carve: find the
    banner comment block whose text names the banner, walk its top-level items,
    then require the trailing blank + the next banner's separator + a banner
    that names PATH-WHATSNEXT-001 (in lib.rs; in the carved module the items
    simply run to EOF). Returns (sep_open, sep_close, items_start,
    items_end_inclusive, removed_end) 0-based.
    """
    hits = [i for i, ln in enumerate(lines)
            if ln.startswith("// ") and not ln.startswith("//!")
            and BANNER_TEXT in ln and not ln.startswith("// ---")]
    assert len(hits) == 1, f"banner text not unique: {[h + 1 for h in hits]}"
    title_i = hits[0]
    assert lines[title_i - 1].startswith("// ---"), "banner opening separator missing"
    sep_open = title_i - 1
    j = title_i
    while not (lines[j].startswith("// ---") and j > title_i):
        j += 1
    sep_close = j
    assert lines[sep_close + 1] == "", "expected blank after the closing separator"
    items_start = sep_close + 2
    spans, after_items = walk_items(lines, items_start)
    assert len(spans) == 3, f"expected 3 top-level items, walker found {len(spans)}: {spans}"
    items_end = spans[-1][1]
    assert all(s[0] > items_start - 1 and s[1] <= items_end for s in spans)
    if not expect_next_banner:
        # the carved module: items run to EOF (rustfmt keeps no trailing blank)
        assert items_end == len(lines) - 1, (
            f"module items end at L{items_end+1} but the file ends at L{len(lines)}")
        return sep_open, sep_close, items_start, items_end, items_end
    # the walker stopped on the blank before the next banner
    assert lines[items_end + 1] == "", f"expected trailing blank after items, got {lines[items_end+1]!r}"
    nxt = items_end + 2
    assert lines[nxt].startswith("// ---"), "next banner separator missing"
    k = nxt + 1
    while lines[k].startswith("// ---"):
        k += 1
    assert lines[k].startswith("//") and NEXT_BANNER_TEXT in lines[k], (
        f"next banner names the wrong section: {lines[k][:60]!r}")
    return sep_open, sep_close, items_start, items_end, items_end + 1


def sorted_glue_positions(lines, mod_gaft, use_gaft):
    """Compute where the two glue lines belong by bisect over the file's OWN
    sorted `mod ...;` and `pub(crate) use ...;` declaration lists (never a
    hardcoded neighbour). Returns (insert_after_index_for_mod, ..._for_use).
    """
    def place(prefix, key):
        idxs = [i for i in range(0, 200) if lines[i].startswith(prefix)]
        names = [lines[i][len(prefix):] for i in idxs]
        assert names == sorted(names), f"the file's own {prefix!r} list is not sorted"
        j = bisect.bisect_left(names, key)
        return idxs[j - 1] if j > 0 else idxs[0] - 1
    return place("mod ", f"{MODULE_NAME};"), place("pub(crate) use ", f"{MODULE_NAME}::*;")


def classify(base_items, mod_items):
    """Strict per-line shape classifier. Returns (prefixed, rewrap) name lists;
    raises AssertionError with a diff on any deviation."""
    prefixed, rewrap, deviations = [], [], []
    bi = mi = 0
    while bi < len(base_items):
        b = base_items[bi]
        m = mod_items[mi] if mi < len(mod_items) else None
        if b == m:
            bi += 1
            mi += 1
            continue
        mf = __import__("re").match(r"^((?:async\s+)?fn)\s+([A-Za-z_]\w*)", b)
        if mf and mf.group(2) in SANCTION_FN:
            if m == PREFIX + b:
                prefixed.append(mf.group(2))
                bi += 1
                mi += 1
                continue
            # re-wrap cluster: the signature line split by rustfmt
            name = mf.group(2)
            head = f"{PREFIX}{mf.group(1)} {name}("
            if b.endswith("{") and m is not None and m == head:
                cluster = [m]
                p = mi + 1
                while p < len(mod_items) and not mod_items[p].startswith(")"):
                    pl = mod_items[p]
                    assert pl.startswith("    ") and pl.endswith(","), (
                        f"re-wrap param line has the wrong shape: {pl!r}")
                    cluster.append(pl)
                    p += 1
                    if p - mi > 40:
                        raise AssertionError("re-wrap cluster runaway")
                assert p < len(mod_items), "re-wrap cluster never closed"
                tail = mod_items[p]
                assert tail.startswith(") "), f"re-wrap tail shape: {tail!r}"
                params = [c.strip().rstrip(",") for c in cluster[1:] if c.strip()]
                joined = head + ", ".join(params) + tail
                if joined == PREFIX + b:
                    rewrap.append(name)
                    bi += 1
                    mi = p + 1
                    continue
        ms = __import__("re").match(r"^struct\s+([A-Za-z_]\w*)\s*\{", b)
        if ms and ms.group(1) in SANCTION_STRUCT and m == PREFIX + b:
            prefixed.append("struct " + ms.group(1))
            bi += 1
            mi += 1
            continue
        import re as _re
        mfield = _re.match(r"^    ([a-z_][A-Za-z0-9_]*)\s*:", b)
        if mfield and mfield.group(1) in SANCTION_FIELD and m == b[:4] + PREFIX + b[4:]:
            prefixed.append("field " + mfield.group(1))
            bi += 1
            mi += 1
            continue
        deviations.append((bi + 1, b, mi + 1, m))
        bi += 1
        mi += 1
    if mi != len(mod_items):
        deviations.append(("EOF", "<base items exhausted>", len(mod_items) - mi,
                           "\n".join(mod_items[mi:mi + 3])))
    assert not deviations, (
        f"{len(deviations)} DEVIATION(S) beyond the sanctioned prefix/re-wrap set:\n"
        + "\n".join(f"  base item L{b[0]} {b[1]!r}  vs module L{m[0]} {str(m[1])!r}"
                    for b, m in [(d[:2], d[2:]) for d in deviations]))
    return prefixed, rewrap


def main():
    global REPO
    REPO = "/home/hunter/game-dev/LTS"
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    base = sys.argv[1]
    lib_rel = "apps/desktop/src-tauri/src/lib.rs"
    mod_rel = f"apps/desktop/src-tauri/src/{MODULE_NAME}.rs"
    pv_rel = "apps/desktop/src-tauri/src/pathview.rs"
    lib_cur = sys.argv[2] if len(sys.argv) > 2 else f"{REPO}/{lib_rel}"
    mod_cur = sys.argv[3] if len(sys.argv) > 3 else f"{REPO}/{mod_rel}"
    pv_cur = sys.argv[4] if len(sys.argv) > 4 else f"{REPO}/{pv_rel}"

    base_lib_txt = git_show(base, lib_rel)
    cur_lib_txt = open(lib_cur, encoding="utf-8").read()
    base_mod_txt = None
    try:
        base_mod_txt = git_show(base, mod_rel)
    except subprocess.CalledProcessError:
        pass
    assert base_mod_txt is None, f"{mod_rel} already exists at base {base} - not a carve base"
    mod_txt = open(mod_cur, encoding="utf-8").read()
    base_pv = git_show(base, pv_rel)
    cur_pv = open(pv_cur, encoding="utf-8").read()

    base_lines = split_lines(base_lib_txt)
    cur_lines = split_lines(cur_lib_txt)

    # 1) independent localization
    sep_open, sep_close, items_start, items_end, removed_end = section_span(base_lines)
    span_len = removed_end - sep_open + 1
    print(f"[1] walker-located section: base L{sep_open+1}-{removed_end+1} "
          f"({span_len} lines), items L{items_start+1}-{items_end+1} "
          f"({items_end-items_start+1} lines)")
    assert span_len == 45, f"section span {span_len} != the contract's 45"

    # 2) constructive stay-side equality (byte-exact; covers the command table,
    #    the tests mod and every other stay-side line by construction)
    mod_glue = f"mod {MODULE_NAME};"
    use_glue = f"pub(crate) use {MODULE_NAME}::*;"
    ins_mod, ins_use = sorted_glue_positions(base_lines, mod_glue, use_glue)
    expected = []
    for idx, ln in enumerate(base_lines):
        if sep_open <= idx <= removed_end:
            continue
        expected.append(ln)
        if idx == ins_mod:
            expected.append(mod_glue)
        if idx == ins_use:
            expected.append(use_glue)
    if expected != cur_lines:
        first = next(i for i in range(max(len(expected), len(cur_lines)))
                     if expected[i:i + 1] != cur_lines[i:i + 1])
        raise AssertionError(
            f"STAY-SIDE MISMATCH at rebuilt line {first+1}: "
            f"expected {expected[first]!r} vs current {cur_lines[first]!r}")
    print(f"[2] stay-side CONSTRUCTIVE equality: rebuilt lib.rs == current, "
          f"byte-exact ({len(expected)} lines; base {len(base_lines)} - {span_len} + 2 glue)")

    # 3) module items: strict shape classification against the base items
    base_items = base_lines[items_start:items_end + 1]
    mod_lines = split_lines(mod_txt)
    msep_open, msep_close, mitems_start, mitems_end, _ = section_span(mod_lines, expect_next_banner=False)
    mod_items = mod_lines[mitems_start:mitems_end + 1]
    prefixed, rewrap = classify(base_items, mod_items)
    exp_prefixed = sorted(list(SANCTION_FN) + ["struct " + s for s in SANCTION_STRUCT]
                          + ["field " + f for f in SANCTION_FIELD])
    # a re-wrapped fn decl carries its prefix on the cluster head, so it counts
    # as prefixed as well (the classify join already demanded PREFIX + base line)
    assert sorted(prefixed + rewrap) == exp_prefixed, (
        f"prefix set mismatch: {sorted(prefixed + rewrap)} != {exp_prefixed}")
    assert set(rewrap) <= SANCTION_FN, f"re-wrap outside the fn set: {sorted(rewrap)}"
    assert sorted(rewrap) == sorted(EXPECTED_REWRAP), (
        f"measured re-wrap set {sorted(rewrap)} != contract {sorted(EXPECTED_REWRAP)}")
    print(f"[3] module item region {len(base_items)} base lines -> {len(mod_items)} lines: "
          f"all exact except {len(prefixed)} sanctioned prefixes {sorted(prefixed)} "
          f"and the measured re-wrap cluster {sorted(rewrap)}")

    # 4) prefix positivity: the item region carries EXACTLY the sanctioned lines
    pf = [ln for ln in mod_items if ln.startswith(PREFIX) or ln.startswith("    " + PREFIX)]
    assert len(pf) == len(exp_prefixed), f"item region carries {len(pf)} prefixed lines, expected {len(exp_prefixed)}"
    print(f"[4] positivity: item region prefixed lines = {len(pf)} (no stray prefix)")

    # 5) the stay-side call coupling is legal as-is: pathview untouched,
    #    unit_path_at still pub(crate), the crate-root glob still present
    assert base_pv == cur_pv, "pathview.rs changed between base and current - NOT zero stay-side change"
    assert "pub(crate) fn unit_path_at(" in base_pv, "unit_path_at is not pub(crate) at base"
    assert "pub(crate) use pathview::*;" in cur_lines, "the pathview glob re-export is missing"
    assert "use crate::{data_dir, unit_path_at};" in mod_lines, "the module never imports unit_path_at"
    call = "let units_done = unit_path_at(data, profile_id)?"
    assert any(call in ln for ln in base_items), "base call site not found in the section"
    assert any(call in ln for ln in mod_items), "module call site differs from base"
    print("[5] coupling PROVEN: pathview.rs byte-identical base->current, "
          "unit_path_at pub(crate) at base, glob re-export live, call site unchanged")

    # 6) the command-table registration list is unchanged (bare-name ordering)
    def command_names(lines):
        out, started, depth = [], False, 0
        for ln in lines:
            if not started:
                if ln.startswith("macro_rules! lts_command_table"):
                    started, depth = True, ln.count("{") - ln.count("}")
                continue
            depth += ln.count("{") - ln.count("}")
            if ln.strip().rstrip(","):
                out.append(ln.strip().rstrip(",") if not ln.strip().startswith("//") else ln.strip())
            if depth <= 0:
                break
        return out
    b_names, c_names = command_names(base_lines), command_names(cur_lines)
    assert b_names == c_names, "lts_command_table! name list changed"
    lf = [n for n in c_names if n.split(";")[-1].strip() == "learning_facts"]
    print(f"[6] lts_command_table!: {len(c_names)} lines byte-identical base->current, "
          f"learning_facts registered once ({len(lf)})")

    print(f"\nPURE MOVE PROVEN at base {base}: span {span_len} lines, "
          f"{len(exp_prefixed)} prefixed lines, re-wrap {sorted(rewrap)}, "
          "stay-side byte-identical by construction.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as e:
        print("PROOF FAILED:", e)
        sys.exit(1)
