#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-A independent byte-identity proof.

The algorithm is deliberately DIFFERENT from the lane's committed runner
(state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move.py). Lane tolerances:
first-prefix-match signature search, first-line==indent+"}" closing, a
one-way base->module per-item compare with a prefix transform, literal-string
anchors for the command span, line-rstrip name lists, and NO whole-file
reconstruction of lib.rs. This reviewer proof instead:

  1. derives every carved item by UNIQUE exact-signature match (count asserted
     == 1) + brace-DEPTH closing detection (string braces in these items are
     balanced; the reconstruction step is the backstop);
  2. reconstructs head lib.rs WHOLE-FILE: base minus the exact deleted base
     ranges plus the 4 glue lines, compared byte-for-byte against the head
     copy (the lane runner never reconstructs lib.rs);
  3. reconciles every git-diff deletion hunk in base coordinates: each deleted
     base range may contain ONLY blank lines outside the carved item ranges,
     every carved range must be fully deleted inside exactly one hunk, and no
     other base line may be deleted;
  4. classifies util.rs / packdata.rs TWO-WAY: every module line must be
     explained (module-doc header / carved item / test-mod wrapper / separator
     blank) AND every base item line must appear exactly once after the
     declared pub(crate) prefix transform (the lane compares one direction);
  5. asserts the moved test byte-identical INCLUDING leading whitespace
     (exact-indent; this lane has no dedent at all - items are column 0 in
     both files, the test keeps its 4-space indent - so the card's
     exact-indent-dedent rule reduces to byte identity, never min-common);
  6. re-derives the command region by brace depth (macro_rules span,
     wire_commands / wire_serve_commands fn spans, SERVE_COMMAND_NAMES line),
     asserts base==head byte-identical and the macro-start..SERVE region at the
     claimed 169 lines, and re-tokenizes both name lists with a regex (not
     line-rstrip): 5 desktop-only + 111 shared, ordered equality;
  7. difflib unified dump of ANY residue; success prints residue counts (0).

Inputs: a probe dir with RENAMED copies (lib_base.rs, lib_head.rs,
util_head.rs, packdata_head.rs). Each copy is sha256-verified against
`git show <sha>:<path>` before use, so the probe runs on copies but is
grounded in git bytes. Base = 1082ded7 (parent of code commit 03e23dfd).

Usage: python3 review_verify.py <probe-dir> [base-sha] [head-sha]
Exit 0 = pure move independently proven.
"""
import difflib
import hashlib
import re
import subprocess
import sys

NL = chr(10)
LIB_PATH = "apps/desktop/src-tauri/src/lib.rs"
UTIL_PATH = "apps/desktop/src-tauri/src/util.rs"
PACKDATA_PATH = "apps/desktop/src-tauri/src/packdata.rs"

FAILURES = []
RESIDUE_DUMPED = False


def fail(msg):
    FAILURES.append(msg)
    print("  FAIL: " + msg)


def dump_residue(expected, actual, label):
    global RESIDUE_DUMPED
    RESIDUE_DUMPED = True
    print("  residue difflib dump (" + label + "):")
    d = list(difflib.unified_diff(expected, actual, "expected", "actual", lineterm=""))
    for line in d[:60]:
        print("    " + line)
    if len(d) > 60:
        print("    ... (" + str(len(d) - 60) + " more diff lines)")


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_lines(path):
    return read_text(path).split(NL)


def git_show(sha, path, repo):
    r = subprocess.run(["git", "-C", repo, "show", sha + ":" + path],
                       capture_output=True, check=True)
    return r.stdout


def wc_count(text):
    # wc -l convention: number of newline characters
    return text.count(NL)


def find_unique(lines, exact, label):
    idxs = [i for i, l in enumerate(lines) if l == exact]
    if len(idxs) != 1:
        fail(label + ": expected exactly 1 line equal to " + repr(exact)
             + ", found " + str(len(idxs)))
        return None
    return idxs[0]


def depth_close(lines, start):
    depth = 0
    opened = False
    for i in range(start, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth > 0:
            opened = True
        elif opened:
            return i
    fail("brace depth never closed from line " + str(start))
    return None


def walk_up(lines, sig):
    start = sig
    while start > 0:
        prev = lines[start - 1].lstrip()
        if prev.startswith("///") or prev.startswith("#["):
            start -= 1
        else:
            break
    # boundary cleanliness: the line above the item must be blank (or EOF)
    if start > 0:
        above = lines[start - 1]
        if above.strip() != "":
            fail("item boundary: line above item is not blank: " + repr(above))
    return start


def derive_item(lines, sig_exact, label, expect_close):
    sig = find_unique(lines, sig_exact, label + " signature")
    if sig is None:
        return None, None
    start = walk_up(lines, sig)
    close = depth_close(lines, sig)
    if close is None:
        return None, None
    if lines[close] != expect_close:
        fail(label + ": closing line is " + repr(lines[close])
             + ", expected " + repr(expect_close))
    return start, close


def is_struct_field(line):
    if not line.startswith("    "):
        return False
    rest = line[4:]
    if rest.startswith("#"):
        return False
    colon = rest.find(":")
    if colon <= 0:
        return False
    name = rest[:colon]
    if not (name[0].isalpha() or name[0] == "_"):
        return False
    return all(c.isalnum() or c == "_" for c in name)


def transform_fn(base_range):
    out = list(base_range)
    # the signature line is the first line NOT starting with /// after walk_up
    for i, l in enumerate(out):
        if not l.lstrip().startswith("///"):
            out[i] = "pub(crate) " + l
            return out, 1
    fail("transform_fn: no signature line found")
    return out, 0


def transform_struct(base_range):
    out = []
    prefixed = 0
    for l in base_range:
        if l.startswith("struct "):
            out.append("pub(crate) " + l)
            prefixed += 1
        elif is_struct_field(l):
            out.append("    pub(crate) " + l[4:])
            prefixed += 1
        else:
            out.append(l)
    return out, prefixed


def parse_diff_hunks(diff_text):
    """Return list of (old_start0, deleted_lines_with_indices) per hunk,
    plus inserted lines in order. Base coordinates, 0-based inclusive."""
    hunks = []
    ins_order = []
    cur = None
    old_pos = 0
    header = re.compile("^@@ -(\\d+)(?:,(\\d+))? \\+(\\d+)(?:,(\\d+))? @@")
    for line in diff_text.split(NL):
        m = header.match(line)
        if m:
            if cur is not None:
                hunks.append(cur)
            old_pos = int(m.group(1)) - 1
            cur = {"old_start": old_pos, "del": [], "ins": []}
            continue
        if cur is None:
            continue
        if line.startswith("+"):
            cur["ins"].append(line[1:])
            ins_order.append(line[1:])
        elif line.startswith("-"):
            cur["del"].append((old_pos, line[1:]))
            old_pos += 1
        elif line.startswith(" "):
            old_pos += 1
        elif line.startswith("\\"):
            pass  # "\ No newline at end of file" - not expected here
    if cur is not None:
        hunks.append(cur)
    return hunks, ins_order


def tokens_between(lines, start_idx, end_idx):
    joined = NL.join(lines[start_idx:end_idx])
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]*", joined)


def main():
    if len(sys.argv) < 2:
        print("usage: review_verify.py <probe-dir> [base-sha] [head-sha]")
        return 2
    probe = sys.argv[1]
    base_sha = sys.argv[2] if len(sys.argv) > 2 else "1082ded7"
    head_sha = sys.argv[3] if len(sys.argv) > 3 else "03e23dfd"
    repo = sys.argv[4] if len(sys.argv) > 4 else "."

    # ---- grounding: renamed copies must equal git bytes ----
    print("=== grounding: probe copies vs git bytes (sha256) ===")
    copies = {
        "lib_base.rs": (base_sha, LIB_PATH),
        "lib_head.rs": (head_sha, LIB_PATH),
        "util_head.rs": (head_sha, UTIL_PATH),
        "packdata_head.rs": (head_sha, PACKDATA_PATH),
    }
    texts = {}
    for name, (sha, path) in copies.items():
        git_bytes = git_show(sha, path, repo)
        with open(probe + "/" + name, "rb") as f:
            file_bytes = f.read()
        if git_bytes != file_bytes:
            fail("copy " + name + " differs from git " + sha + ":" + path)
        texts[name] = file_bytes.decode("utf-8")
        print("  " + name + " sha256=" + hashlib.sha256(file_bytes).hexdigest()[:16]
              + " matches-git=" + str(git_bytes == file_bytes))

    base = texts["lib_base.rs"].split(NL)
    head = texts["lib_head.rs"].split(NL)
    util = texts["util_head.rs"].split(NL)
    packdata = texts["packdata_head.rs"].split(NL)

    print("")
    print("=== line counts (wc -l convention) ===")
    counts = {
        "lib base": (wc_count(texts["lib_base.rs"]), 26152),
        "lib head": (wc_count(texts["lib_head.rs"]), 26023),
        "util": (wc_count(texts["util_head.rs"]), 78),
        "packdata": (wc_count(texts["packdata_head.rs"]), 70),
    }
    for label, (got, want) in counts.items():
        ok = got == want
        if not ok:
            fail(label + " wc=" + str(got) + ", claimed " + str(want))
        print("  " + label + ": " + str(got) + " (claimed " + str(want) + ") "
              + ("OK" if ok else "MISMATCH"))

    # ---- carved item specs: (label, base sig exact, module sig exact, kind) ----
    ITEMS = [
        ("fn dimension_kebab", "fn dimension_kebab(d: lts_domain::ActivityModality) -> &'static str {",
         "pub(crate) fn dimension_kebab(d: lts_domain::ActivityModality) -> &'static str {", "fn"),
        ("fn parse_dimension", "fn parse_dimension(s: &str) -> Option<lts_domain::ActivityModality> {",
         "pub(crate) fn parse_dimension(s: &str) -> Option<lts_domain::ActivityModality> {", "fn"),
        ("fn parse_state", "fn parse_state(s: &str) -> Option<lts_domain::MasteryState> {",
         "pub(crate) fn parse_state(s: &str) -> Option<lts_domain::MasteryState> {", "fn"),
        ("fn fnv1a", "fn fnv1a(s: &str) -> u64 {",
         "pub(crate) fn fnv1a(s: &str) -> u64 {", "fn"),
        ("struct PackGoals", "struct PackGoals {", "pub(crate) struct PackGoals {", "struct"),
        ("struct PackGoal", "struct PackGoal {", "pub(crate) struct PackGoal {", "struct"),
        ("struct PackPrereq", "struct PackPrereq {", "pub(crate) struct PackPrereq {", "struct"),
        ("fn now_secs", "fn now_secs() -> u64 {", "pub(crate) fn now_secs() -> u64 {", "fn"),
        ("fn rfc3339_utc", "fn rfc3339_utc(secs: u64) -> String {",
         "pub(crate) fn rfc3339_utc(secs: u64) -> String {", "fn"),
    ]
    TEST_SIG = "    fn rfc3339_conversion_is_correct() {"

    print("")
    print("=== strict item derivation (unique exact signature + brace depth) ===")
    base_ranges = {}
    for label, bsig, msig, kind in ITEMS:
        s, c = derive_item(base, bsig, label + " [base]", "}")
        if s is None:
            continue
        base_ranges[label] = (s, c)
        ms, mc = derive_item(util if "dimension_kebab" in label or "fnv1a" in label
                             or "now_secs" in label or "rfc3339_utc" in label else packdata,
                             msig, label + " [module]", "}")
        if ms is None:
            continue
        base_item = base[s:c + 1]
        mod_item = util[ms:mc + 1] if label in (
            "fn dimension_kebab", "fn fnv1a", "fn now_secs", "fn rfc3339_utc") \
            else packdata[ms:mc + 1]
        tf, prefixed = (transform_fn(base_item) if kind == "fn"
                        else transform_struct(base_item))
        exact = tf == mod_item
        if not exact:
            fail(label + ": transformed base != module item")
            dump_residue(tf, mod_item, label)
        print("  " + label.ljust(22) + " base=" + str(len(base_item)).rjust(3)
              + " mod=" + str(len(mod_item)).rjust(3)
              + " prefixed=" + str(prefixed) + " exact=" + str(exact))

    # moved test: byte-identical incl. indent
    ts, tc = derive_item(base, TEST_SIG, "test [base]", "    }")
    ums, umc = derive_item(util, TEST_SIG, "test [module]", "    }")
    if ts is not None and ums is not None:
        base_test = base[ts:tc + 1]
        mod_test = util[ums:umc + 1]
        exact = base_test == mod_test
        indent_exact = all(
            len(b) - len(b.lstrip()) == len(m) - len(m.lstrip())
            for b, m in zip(base_test, mod_test))
        if not exact:
            fail("moved test not byte-identical")
            dump_residue(base_test, mod_test, "test")
        print("  test rfc3339          base=" + str(len(base_test)).rjust(3)
              + " mod=" + str(len(mod_test)).rjust(3)
              + " byte-exact=" + str(exact) + " indent-exact=" + str(indent_exact))
    else:
        fail("moved test derivation failed")

    # ---- diff hunk reconciliation (base coordinates) ----
    print("")
    print("=== deletion-hunk reconciliation (git diff, base coordinates) ===")
    r = subprocess.run(["git", "-C", repo, "diff", base_sha, head_sha, "--", LIB_PATH],
                       capture_output=True, text=True, check=True)
    hunks, ins_order = parse_diff_hunks(r.stdout)
    del_hunks = [h for h in hunks if h["del"]]
    ins_hunks = [h for h in hunks if h["ins"]]
    print("  hunks: " + str(len(hunks)) + " total, " + str(len(del_hunks))
          + " with deletions, " + str(len(ins_hunks)) + " with insertions")
    if len(del_hunks) != 5:
        fail("expected 5 deletion hunks, found " + str(len(del_hunks)))

    carved = sorted((s, c, label) for label, (s, c) in base_ranges.items())
    ts_range = (ts, tc, "test rfc3339_conversion_is_correct") if ts is not None else None
    all_carved = carved + ([ts_range] if ts_range else [])

    deleted_idx = set()
    for h in del_hunks:
        idxs = [i for i, _ in h["del"]]
        s, e = min(idxs), max(idxs)
        if idxs != list(range(s, e + 1)):
            fail("hunk deletion indices not contiguous: " + str(idxs[:5]))
        # blank-or-carved check
        item_cover = [lab for cs, ce, lab in all_carved if cs >= s and ce <= e]
        for cs, ce, lab in all_carved:
            if cs < e + 1 and cs >= s and not (ce <= e):
                fail("carved item " + lab + " split across/ending past hunk range")
        for i in range(s, e + 1):
            if i in deleted_idx:
                fail("base line " + str(i) + " deleted by two hunks")
            deleted_idx.add(i)
            if base[i].strip() == "":
                continue
            inside = any(cs <= i <= ce for cs, ce, _ in all_carved)
            if not inside:
                fail("deleted non-blank base line " + str(i) + " outside any carved item: "
                     + repr(base[i]))
        print("  hunk base range [" + str(s) + ".." + str(e) + "] items="
              + str(len(item_cover)) + " deleted_lines=" + str(len(idxs)))

    missing = [lab for cs, ce, lab in all_carved
               if not any(cs >= s and ce <= e
                          for s, e in [(min(i for i, _ in h["del"]),
                                        max(i for i, _ in h["del"])) for h in del_hunks])]
    if missing:
        fail("carved items not fully deleted by any hunk: " + str(missing))

    # ---- whole-file reconstruction ----
    print("")
    print("=== whole-file reconstruction: head == base - deletions + glue ===")
    glue_packdata = "mod packdata;"
    glue_util = "mod util;"
    glue_use_packdata = ("pub(crate) use packdata::{PackGoal, PackGoals, PackPrereq, "
                         "parse_dimension, parse_state};")
    glue_use_util = ("pub(crate) use util::{dimension_kebab, fnv1a, now_secs, "
                     "rfc3339_utc};")
    rebuilt = [l for i, l in enumerate(base) if i not in deleted_idx]
    # insert glue at the positions the diff shows (recompute indices after
    # each insertion - the list shifts)
    i_packcache = find_unique(rebuilt, "mod packcache;", "mod packcache")
    if i_packcache is not None:
        rebuilt.insert(i_packcache + 1, glue_packdata)
    i_scenarios = find_unique(rebuilt, "mod scenarios;", "mod scenarios")
    if i_scenarios is not None:
        rebuilt.insert(i_scenarios + 1, glue_util)
        rebuilt.insert(i_scenarios + 2, glue_use_packdata)
        rebuilt.insert(i_scenarios + 3, glue_use_util)
    exact = rebuilt == head
    if not exact:
        fail("whole-file reconstruction mismatch")
        dump_residue(head, rebuilt, "lib.rs reconstruction")
    print("  reconstructed == head lib.rs byte-for-byte: " + str(exact)
          + " (" + str(len(rebuilt)) + " vs " + str(len(head)) + " split lines)")

    # glue content assertions
    for g in (glue_packdata, glue_util, glue_use_packdata, glue_use_util):
        n = sum(1 for l in head if l == g)
        if n != 1:
            fail("glue line occurs " + str(n) + " times in head: " + repr(g))
    print("  4 glue lines present exactly once each in head: OK")

    # ---- module two-way classification ----
    print("")
    print("=== module files: two-way classification (every line explained) ===")

    def classify_module(file_lines, label, header_min, extra_ranges):
        # extra_ranges: list of (start, end) 0-based inclusive covered ranges
        # (carved items + wrapper blocks) IN THE MODULE FILE
        covered = set()
        for s, e in extra_ranges:
            if s > e:
                continue
            if any(i in covered for i in range(s, e + 1)):
                fail(label + ": overlapping covered ranges at " + str(s) + ".." + str(e))
            covered.update(range(s, e + 1))
        # header: leading run of //! lines
        h = 0
        while h < len(file_lines) and file_lines[h].lstrip().startswith("//!"):
            h += 1
        if h < header_min:
            fail(label + ": module-doc header run is " + str(h) + " lines, expected >= "
                 + str(header_min))
        covered.update(range(0, h))
        # walk the rest: blanks are separators; everything else must be covered
        uncovered = []
        for i in range(h, len(file_lines)):
            if file_lines[i].strip() == "" or i in covered:
                continue
            uncovered.append((i, file_lines[i]))
        if uncovered:
            fail(label + ": " + str(len(uncovered)) + " unclassified module lines, e.g. "
                 + repr(uncovered[0][1]) + " at line " + str(uncovered[0][0]))
            dump_residue(["<classified>"], [u[1] for u in uncovered], label + " residue")
        print("  " + label + ": header=" + str(h) + " covered_item_lines="
              + str(sum(e - s + 1 for s, e in extra_ranges if s <= e)) + " total="
              + str(len(file_lines)) + " unclassified=" + str(len(uncovered)))

    # util: 4 items + wrapper; derive ranges in file order
    util_ranges = []
    for label, bsig, msig, kind in ITEMS:
        if label not in ("fn dimension_kebab", "fn fnv1a", "fn now_secs", "fn rfc3339_utc"):
            continue
        ms, mc = derive_item(util, msig, label + " [util]", "}")
        if ms is not None:
            util_ranges.append((ms, mc))
    util_ranges.sort()
    # wrapper: #[cfg(test)] / mod tests { / use super::*; / blank / test / }
    w1 = find_unique(util, "#[cfg(test)]", "util #[cfg(test)]")
    w2 = find_unique(util, "mod tests {", "util mod tests {")
    w3 = find_unique(util, "    use super::*;", "util use super::*")
    util_covered = list(util_ranges)
    if w1 is not None and w2 is not None and w3 is not None:
        if w2 != w1 + 1 or w3 != w2 + 1:
            fail("util test-mod wrapper lines not adjacent as expected")
        util_covered.append((w1, w3))
        if ums is not None:
            util_covered.append((ums, umc))
            if util[umc + 1] != "}":
                fail("util tests mod closing brace missing at " + str(umc + 1))
            else:
                util_covered.append((umc + 1, umc + 1))
        else:
            fail("util moved-test range not derived")
    else:
        fail("util test-mod wrapper not found")
    classify_module(util, "util.rs", 1, util_covered)

    pack_ranges = []
    for label, bsig, msig, kind in ITEMS:
        if label in ("fn dimension_kebab", "fn fnv1a", "fn now_secs", "fn rfc3339_utc"):
            continue
        ms, mc = derive_item(packdata, msig, label + " [packdata]", "}")
        if ms is not None:
            pack_ranges.append((ms, mc))
    pack_ranges.sort()
    classify_module(packdata, "packdata.rs", 1, pack_ranges)

    # ---- command region ----
    print("")
    print("=== command region (brace-depth spans + regex name lists) ===")
    MACRO_SIG = "macro_rules! lts_command_table {"
    SERVE_LINE = "pub(crate) const SERVE_COMMAND_NAMES: &[&str] = lts_command_table!(emit_serve_command_names;);"

    def region(lines, label):
        ms = find_unique(lines, MACRO_SIG, label + " macro sig")
        if ms is None:
            return None
        mc = depth_close(lines, ms)
        wi = find_unique(lines,
                         "fn wire_commands(builder: tauri::Builder<tauri::Wry>) -> tauri::Builder<tauri::Wry> {",
                         label + " wire_commands sig")
        wc = depth_close(lines, wi) if wi is not None else None
        wsi = None
        for i, l in enumerate(lines):
            if l == "fn wire_serve_commands(":
                wsi = i
                break
        wsc = depth_close(lines, wsi) if wsi is not None else None
        si = find_unique(lines, SERVE_LINE, label + " SERVE_COMMAND_NAMES")
        return {"macro": (ms, mc), "wire": (wi, wc), "wire_serve": (wsi, wsc),
                "serve": si, "macro_span_lines": (mc - ms + 1) if mc else None}

    rb = region(base, "base")
    rh = region(head, "head")
    if rb and rh:
        for key in ("macro", "wire", "wire_serve"):
            b_span = base[rb[key][0]:rb[key][1] + 1]
            h_span = head[rh[key][0]:rh[key][1] + 1]
            exact = b_span == h_span
            if not exact:
                fail(key + " span differs base vs head")
                dump_residue(b_span, h_span, key)
            print("  " + key.ljust(10) + " span " + str(rb[key][1] - rb[key][0] + 1)
                  + " lines, byte-identical=" + str(exact))
        region_span_b = base[rb["macro"][0]:rb["serve"] + 1]
        region_span_h = head[rh["macro"][0]:rh["serve"] + 1]
        exact = region_span_b == region_span_h
        if not exact:
            fail("macro-start..SERVE region differs base vs head")
            dump_residue(region_span_b, region_span_h, "command region")
        print("  macro-start..SERVE_COMMAND_NAMES region: " + str(len(region_span_b))
              + " lines (claimed 169), byte-identical=" + str(exact))
        if len(region_span_b) != 169:
            fail("region is " + str(len(region_span_b)) + " lines, claimed 169")

        # name lists: regex tokens
        def desk_list(lines, reg):
            wi, wc = reg["wire"]
            j = None
            for i in range(wi, wc + 1):
                if lines[i].strip() == "emit_generate_handler;":
                    j = i + 1
                    break
            k = j
            while k <= wc and "))" not in lines[k]:
                k += 1
            return tokens_between(lines, j, k)

        def shared_list(lines, reg):
            ms, mc = reg["macro"]
            j = None
            for i in range(ms, mc + 1):
                if "$($desktop_only,)*" in lines[i]:
                    j = i + 1
                    break
            k = j
            while k <= mc and lines[k].strip() != ")":
                k += 1
            return tokens_between(lines, j, k)

        db, dh = desk_list(base, rb), desk_list(head, rh)
        sb, sh = shared_list(base, rb), shared_list(head, rh)
        for label, b, h in (("desktop-only", db, dh), ("shared", sb, sh)):
            exact = b == h
            if not exact:
                fail(label + " name list differs base vs head")
                dump_residue(b, h, label)
            print("  " + label.ljust(13) + " " + str(len(b)) + " idents, ordered-equal="
                  + str(exact) + (" first=" + b[0] + " last=" + b[-1] if b else ""))
        if len(db) != 5 or len(sb) != 111:
            fail("name-list counts changed: desktop=" + str(len(db)) + " shared="
                 + str(len(sb)))
        print("  total command names: " + str(len(db) + len(sb)) + " (claimed 116)")

    # ---- presence / absence ----
    print("")
    print("=== carved definitions gone from head; neighbours stay ===")
    CARVED_FNS = ["dimension_kebab", "fnv1a", "now_secs", "rfc3339_utc",
                  "parse_dimension", "parse_state"]
    CARVED_STRUCTS = ["PackGoals", "PackGoal", "PackPrereq"]
    NEIGHBORS = ["parse_goal_modality", "split_item_id", "goal_derived_state",
                 "derive_pairs", "band_sort_key", "reason_kebab", "kind_kebab",
                 "state_kebab", "band_kebab"]
    for name in CARVED_FNS:
        pat = "fn " + name + "("
        present = any(pat in l and not l.strip().startswith("//") for l in head)
        if present:
            fail("carved fn " + name + " still defined in head")
    for name in CARVED_STRUCTS:
        pat = "struct " + name + " {"
        present = any(pat in l for l in head)
        if present:
            fail("carved struct " + name + " still defined in head")
    print("  carved fns/structs absent from head lib.rs: "
          + str(not any(("fn " + n + "(" in l) for n in CARVED_FNS for l in head)
                and not any(("struct " + n + " {" in l) for n in CARVED_STRUCTS for l in head)))
    stay_ok = all(any(("fn " + n + "(" in l) for l in head) for n in NEIGHBORS)
    if not stay_ok:
        fail("a neighbour fn is missing from head lib.rs")
    print("  neighbours stay in lib.rs (" + str(len(NEIGHBORS)) + "): " + str(stay_ok))
    # derive_pairs / band_sort_key must NOT have moved into the modules
    leak = [n for n in ("derive_pairs", "band_sort_key")
            if any(n in l for l in util) or any(n in l for l in packdata)]
    if leak:
        fail("stay-side helpers leaked into modules: " + str(leak))
    print("  derive_pairs/band_sort_key absent from util.rs+packdata.rs: "
          + str(not leak))

    print("")
    if FAILURES:
        print("RESULT: MISMATCH (" + str(len(FAILURES)) + " failures)")
        for f in FAILURES:
            print("  - " + f)
        return 1
    print("RESULT: PURE MOVE INDEPENDENTLY PROVEN")
    print("  residue dumped: " + str(RESIDUE_DUMPED) + " (must be False)")
    print("  failures: 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())