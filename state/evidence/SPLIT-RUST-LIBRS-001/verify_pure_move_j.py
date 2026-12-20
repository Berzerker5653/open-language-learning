#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-J pure-move proof runner.

Usage: python3 verify_pure_move_j.py <BASE_SHA>

Proves the slice-J carve (SPEECH-003 model manager -> speech_models.rs) is a
pure move against the pre-carve tree at <BASE_SHA>:

  1. git-patch removal oracle: the unified diff of lib.rs base..HEAD must be
     exactly one deletion of the contiguous 64-line SPEECH-003 range
     (banner .. trailing blank) plus two pure insertion lines (the glue).
     Applying that patch model to base lib.rs must reproduce head lib.rs
     BYTE-EXACT (removal exactness + glue at rustfmt-sorted positions).
  2. whole-section identity (reverse direction): the module's item region
     with the sanctioned 'pub(crate) ' prefixes taken OFF the four fn decl
     lines must equal the base section's item range byte-for-byte, blanks
     and separators included. Re-wrap tolerance must NEVER fire (measured
     re-wrap set is EMPTY - the slice E/H pattern): every prefixed line
     <= 100 chars is measured and asserted, and any inexact alignment is a
     failure.
  3. per-decl identity, independent mechanism: for each of the four names,
     anchor on the prefixed decl line in the module, walk BACK over the
     contiguous doc/attribute run, brace-balance FORWARD from the first
     '{', strip the prefix, and compare byte-exact to the same-range item in
     base. POSITIVE assertion: the four decl lines must carry the prefix;
     the module item region must carry EXACTLY 4 prefixes total (no struct
     or field lines exist in this section - any other prefixed line fails).
  4. command-table byte identity: the lts_command_table! macro DEFINITION
     span (string/comment-aware brace balance anchored at the macro's own
     brace - the REVIEW-G machinery) is byte-identical base vs head, and the
     three carved commands (available_models, install_model, delete_model)
     are still listed.
  5. sanity: the four defs are gone from lib.rs; the adjacent sections
     (K-01 before, K-46 after) are untouched; the glue lines are present;
     the module banner block is byte-identical to the base banner block.

Independence note (card requirement): carve_slice_j.py FORWARDS-derives the
section from its own banner anchor scan, pushes prefixes into base lines and
splices lib.rs directly. This runner verifies in REVERSE: the removal range
comes from the committed git PATCH (never from the carve's anchor scan), the
module items are prefix-STRIPPED and compared back onto the patch-derived
base lines, per-decl ranges are anchored-and-walked-back (not banner-scoped),
and the macro span is string/comment-aware. Shared contract (names, prefix
set, empty re-wrap set); disjoint verification path.

Exit 0 = proven. Exit 1 = proof failed (details printed).
"""
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/speech_models.rs"

PREFIX_FNS = ["available_models", "install_model_at", "install_model", "delete_model"]
PREFIX = "pub(crate) "

BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE = "// SPEECH-003"
NEIGHBOR_BEFORE = "// K-01"
NEIGHBOR_AFTER = "// K-46"
CARVED_COMMANDS = ["available_models", "install_model", "delete_model"]
MACRO_DEF = "macro_rules! lts_command_table"


def git(*args):
    return subprocess.run(
        ["git", "-C", REPO] + list(args), capture_output=True, text=True, check=True
    ).stdout


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    base = sys.argv[1]
    failures = []

    base_lib = git("show", f"{base}:{LIB}").splitlines()
    head_lib = open(f"{REPO}/{LIB}", encoding="utf-8").read().splitlines()
    mod_lines = open(f"{REPO}/{MOD}", encoding="utf-8").read().splitlines()

    # ---- 1. git-patch removal oracle -------------------------------------
    patch = git("diff", f"{base}..HEAD", "--", LIB)
    del_lines, ins_lines = [], []
    base_no = 0
    for ln in patch.splitlines():
        if ln.startswith("@@"):
            m = re.search(r"-(\d+)", ln)
            assert m, f"unparseable hunk header: {ln!r}"
            base_no = int(m.group(1))
        elif ln.startswith("-") and not ln.startswith("---"):
            del_lines.append((base_no, ln[1:]))
            base_no += 1
        elif ln.startswith("+") and not ln.startswith("+++"):
            ins_lines.append(ln[1:])
        elif ln.startswith(" ") or ln.startswith("\\"):
            if ln.startswith(" "):
                base_no += 1
    nums = [n for n, _ in del_lines]
    contiguous = nums == list(range(nums[0], nums[0] + len(nums))) if nums else False
    if not (len(del_lines) == 64 and contiguous):
        failures.append(
            f"patch removal not the expected contiguous 64-line range: "
            f"{len(del_lines)} del lines, contiguous={contiguous}, span={nums[:1]}..{nums[-1:]}"
        )
    elif sorted(n for n, _ in del_lines) != sorted(range(nums[0], nums[0] + 64)):
        failures.append("patch removal span mismatch")
    else:
        print(f"[ok] patch oracle: single contiguous 64-line removal (base L{nums[0]}-L{nums[0]+63})")
    if sorted(ins_lines) != sorted(["mod speech_models;", "pub(crate) use speech_models::*;"]):
        failures.append(f"patch insertion lines unexpected: {ins_lines!r}")
    else:
        print("[ok] patch oracle: exactly the two glue insertion lines")
    # byte-pinned reconstruction: base minus removed range, glue inserted after
    # 'mod settings;' and 'pub(crate) use settings::*;' respectively
    if del_lines and contiguous:
        removed_set = set(nums)
        removed = [ln for _, ln in del_lines]
        exp = []
        for i, ln in enumerate(base_lib, start=1):
            if i in removed_set:
                continue
            exp.append(ln)
            if ln == "mod settings;":
                exp.append("mod speech_models;")
            elif ln == "pub(crate) use settings::*;":
                exp.append("pub(crate) use speech_models::*;")
        if exp == head_lib:
            print("[ok] lib.rs removal exactness: head == base - carve + glue, byte-exact")
        else:
            for k in range(max(len(exp), len(head_lib))):
                a = exp[k] if k < len(exp) else "<eof>"
                b = head_lib[k] if k < len(head_lib) else "<eof>"
                if a != b:
                    failures.append(f"lib.rs reconstruction differs at line {k+1}:\n  exp: {a!r}\n  got: {b!r}")
                    break
            else:
                failures.append(f"lib.rs line count differs: {len(exp)} vs {len(head_lib)}")
        base_section = removed  # the 64 lines as the patch says
    else:
        base_section = []

    # ---- 2/3. module: banner identity, reverse strip, per-decl ------------
    if base_section:
        # banner block = first 3 lines of the removed range
        bb = base_section[0:3]
        try:
            m_title = mod_lines.index(bb[1])
        except ValueError:
            m_title = -1
        if mod_lines[m_title - 1 : m_title + 2] != bb:
            failures.append("module banner block not byte-identical to base banner block")
        else:
            print(f"[ok] banner block byte-identical ({len(bb)} lines)")
        # module item region: after banner closing sep + blank
        m_items = mod_lines[m_title + 3 :]
        base_items = base_section[4:-1]  # minus banner, leading blank, trailing blank
        # reverse strip: remove PREFIX only from the 4 fn decl lines
        stripped, strip_count = [], 0
        for ln in m_items:
            m = re.match(r"^pub\(crate\) (?:async )?fn ([A-Za-z_]\w*)", ln)
            if m and m.group(1) in PREFIX_FNS:
                stripped.append(ln[len(PREFIX) :])
                strip_count += 1
            else:
                stripped.append(ln)
        if stripped == base_items:
            print(
                f"[ok] whole-section identity (reverse strip): module {len(m_items)} item lines "
                f"== base {len(base_items)} item lines byte-exact; re-wrap tolerance NEVER fired"
            )
        else:
            for k in range(max(len(stripped), len(base_items))):
                a = base_items[k] if k < len(base_items) else "<eof>"
                b = stripped[k] if k < len(stripped) else "<eof>"
                if a != b:
                    failures.append(f"module vs base differs at item line {k+1}:\n  base: {a!r}\n  mod:  {b!r}")
                    break
            else:
                failures.append(f"module item line count differs: {len(stripped)} vs {len(base_items)}")
        # POSITIVE prefix assertions + exact prefix count (no struct/field
        # lines in this section -> exactly 4 prefixes allowed total)
        all_prefixed = [ln for ln in m_items if PREFIX in ln]
        if strip_count != 4 or len(all_prefixed) != 4:
            failures.append(
                f"prefix count anomaly: stripped {strip_count} decl prefixes, "
                f"{len(all_prefixed)} prefixed lines total (expected 4/4)"
            )
        for name in PREFIX_FNS:
            if not any(ln.startswith(PREFIX + (f"async fn {name}(" if name != "install_model_at" else f"fn {name}(")) for ln in m_items):
                failures.append(f"POSITIVE: sanctioned prefix missing on '{name}' decl line")
        # per-decl anchor-and-walk-back identity (independent mechanism)
        for name in PREFIX_FNS:
            try:
                di = next(i for i, ln in enumerate(mod_lines) if re.match(rf"^{re.escape(PREFIX)}(async )?fn {re.escape(name)}\b", ln))
                s = di
                while s > 0 and (mod_lines[s - 1].startswith("///") or mod_lines[s - 1].startswith("#[")):
                    s -= 1
                d = 0
                e = di
                started = False
                for j in range(di, len(mod_lines)):
                    d += mod_lines[j].count("{") - mod_lines[j].count("}")
                    if "{" in mod_lines[j]:
                        started = True
                    if started and d == 0:
                        e = j
                        break
                mod_item = mod_lines[s : e + 1]
                strip_item = [ln[len(PREFIX) :] if ln.startswith(PREFIX) else ln for ln in mod_item]
                b_start = next(i for i, ln in enumerate(base_lib) if re.match(rf"^(async )?fn {re.escape(name)}\b", ln))
                bs = b_start
                while bs > 0 and (base_lib[bs - 1].startswith("///") or base_lib[bs - 1].startswith("#[")):
                    bs -= 1
                d = 0
                started = False
                be = b_start
                for j in range(b_start, len(base_lib)):
                    d += base_lib[j].count("{") - base_lib[j].count("}")
                    if "{" in base_lib[j]:
                        started = True
                    if started and d == 0:
                        be = j
                        break
                base_item = base_lib[bs : be + 1]
                if strip_item == base_item:
                    print(f"[ok] per-decl {name}: anchor+walk-back range byte-identical after strip ({len(base_item)} lines)")
                else:
                    failures.append(f"per-decl {name}: item range differs")
            except StopIteration:
                failures.append(f"per-decl {name}: anchor not found")
        # width measurement (the empty-rewrap justification)
        widths = [len(ln) for ln in all_prefixed]
        over = [ln for ln in all_prefixed if len(ln) > 100]
        print(f"[ok] re-wrap measurement: {len(all_prefixed)} prefixed lines, max width {max(widths)} <= 100; over-width: {len(over)} (rewrap set EMPTY, slice E/H pattern)")
        if over:
            failures.append(f"over-width prefixed lines: {over}")
        if not any(ln == "" for ln in mod_lines[:m_title]):
            pass  # header shape not contractual; only presence checked below

    # ---- 4. command-table byte identity (string/comment-aware span) ------
    def macro_span(lines):
        start = next(i for i, ln in enumerate(lines) if ln.startswith(MACRO_DEF))
        depth, j = 0, start
        in_str = in_chr = in_line_c = in_blk_c = False
        while j < len(lines):
            ln = lines[j]
            k = 0
            while k < len(ln):
                c = ln[k]
                nxt = ln[k + 1] if k + 1 < len(ln) else ""
                if in_line_c:
                    pass
                elif in_blk_c:
                    if c == "*" and nxt == "/":
                        in_blk_c = False
                        k += 1
                elif in_str:
                    if c == "\\":
                        k += 1
                    elif c == '"':
                        in_str = False
                elif in_chr:
                    if c == "\\":
                        k += 1
                    elif c == "'":
                        in_chr = False
                elif c == "/" and nxt == "/":
                    in_line_c = True
                elif c == "/" and nxt == "*":
                    in_blk_c = True
                elif c == '"':
                    in_str = True
                elif c == "'":
                    in_chr = True
                elif c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0 and j > start:
                        return lines[start : j + 1]
                k += 1
            in_line_c = False  # comments do not span lines
            j += 1
        raise AssertionError("unterminated macro definition")

    try:
        bm, hm = macro_span(base_lib), macro_span(head_lib)
        if bm != hm:
            failures.append(f"command-table macro definition differs ({len(bm)} vs {len(hm)} lines)")
        else:
            print(f"[ok] lts_command_table! macro definition byte-identical ({len(bm)} lines, string/comment-aware span)")

        # every lts_command_table! INVOCATION (paren-balanced from the call
        # token) - the card pins "definition AND registration order
        # byte-identical". install_model is registered through an invocation
        # (wire_commands), not the definition's list.
        def invocation_spans(lines):
            spans = []
            for i, ln in enumerate(lines):
                p = ln.find("lts_command_table!(")
                if p == -1:
                    continue
                depth, started = 0, False
                for j in range(i, len(lines)):
                    seg = lines[j] if j == i else lines[j]
                    for c in seg:
                        if c == "(":
                            depth += 1
                            started = True
                        elif c == ")":
                            depth -= 1
                            if started and depth == 0:
                                spans.append((j, lines[i : j + 1]))
                                break
                    else:
                        continue
                    break
            return spans

        bi, hi = invocation_spans(base_lib), invocation_spans(head_lib)
        if [s for _, s in bi] != [s for _, s in hi]:
            failures.append(f"lts_command_table! invocation spans differ ({len(bi)} vs {len(hi)})")
        else:
            print(f"[ok] all {len(hi)} lts_command_table! invocation spans byte-identical (registration order pinned)")
        reg_text = "\n".join("\n".join(s) for _, s in hi) + "\n".join(bm)
        for cmd in CARVED_COMMANDS:
            if not re.search(rf"^\s*{re.escape(cmd)},?$", reg_text, re.M):
                failures.append(f"carved command '{cmd}' missing from the lts_command_table! definition/invocations")
            else:
                print(f"[ok] carved command '{cmd}' still registered in lts_command_table! (definition or invocation, byte-identical)")
    except StopIteration:
        failures.append("lts_command_table! macro definition not found")

    # ---- 5. sanity --------------------------------------------------------
    decl_re = re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)")
    for name in PREFIX_FNS:
        for ln in head_lib:
            m = decl_re.match(ln)
            if m and m.group(1) == name:
                failures.append(f"carved def '{name}' still declared in head lib.rs")
    head_text = "\n".join(head_lib)
    if NEIGHBOR_BEFORE not in head_text or NEIGHBOR_AFTER not in head_text:
        failures.append("adjacent section banner missing from head lib.rs")
    if "mod speech_models;" not in head_lib or "pub(crate) use speech_models::*;" not in head_lib:
        failures.append("glue line missing from head lib.rs")
    if not failures:
        print("[ok] sanity: carved defs gone, K-01/K-46 neighbors intact, glue present")

    if failures:
        print("\nPROOF FAILED:")
        for f in failures:
            print("  - " + f)
        return 1
    print("\nPROOF PASSED: slice-J carve is a pure move (base " + base[:8] + ").")
    return 0


if __name__ == "__main__":
    sys.exit(main())
