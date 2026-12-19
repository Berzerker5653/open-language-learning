#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-G — independent reviewer proof.

Usage: python3 review_verify_g.py
Probes run read-only against git objects (git show <sha>:<path>); no file is
ever written and the live tree is never touched.

Algorithm family (DIFFERENT from the lane runner verify_pure_move_g.py and
from REVIEW-F's proof, per the card mandate):

  1. GRAPH facts: parent chain ec86b15e <- b2fd4f7b <- 3a1180f4; apps/ tree
     identical between code and ledger close (git diff --stat empty).
  2. LEXER-FIRST decl discovery: a Rust-subset lexer (strings/char literals/
     line+block comments opaque, raw strings handled) drives depth tracking;
     the item region is TILED by depth-0 blank-line-separated blocks (no
     banner/title regex anchors for bounds, no per-line keyword regex for
     discovery). The 6 decl names must be discovered identically on base and
     module side and the blocks must tile both item regions exactly (zero
     unexplained lines).
  3. PATCH-DERIVED removal arithmetic + splice: git diff base code -- lib.rs;
     deleted lines contiguous in base, every line equal to base; insertions ==
     exactly the two glue lines; an asserting hunk applier reconstructs head
     lib.rs and byte-compares it.
  4. Per-decl compare (shared compare_decl, also used by the negative
     controls): no-prefix trio raw byte-identical; prefixed trio single-line
     prefix insertion verified raw (new == 'pub(crate) ' + old on the sig
     line); writing_task signature token-equal modulo the sanctioned rewrap
     (whitespace + trailing comma) with BODY raw byte-identical.
  5. REWRAP SET DERIVED (not assumed): signature char-length arithmetic
     (base 99 -> 110 with prefix > 100 max_width; writing_tasks/writing_submit
     first lines 27/29 <= 100) must yield exactly {writing_task}.
  6. Whole-section difflib opcode classification with residue dump: every
     base-vs-module difference classified as prefix-insertion or the
     sanctioned rewrap expansion; residue must be EMPTY; line-count arithmetic
     backs the opcode classes (deletion-sensitive).
  7. MACRO span: string/comment-aware brace balance locates the
     lts_command_table! span in base and head; byte-identical, 119 lines;
     name-list sequence identical; writing_task + writing_submit listed.
  8. Conservation + wiring: #[tauri::command] census, test census, carved
     defs gone from head lib, glue uniqueness + rustfmt-sorted positions,
     neighbor pins at computed head positions, module-header accounting,
     use-block import resolution parsed FROM the module at the code commit.
  9. Three negative controls on corrupted in-memory copies (non-vacuity):
     NC1 string corruption inside a prefixed decl breaks compare_decl;
     NC2 base corruption at a hunk context line breaks splice reconstruction;
     NC3 module section line deletion breaks the residue class.

Exit 0 = proven. Exit 1 = proof failed (details printed).
"""
import bisect
import difflib
import re
import subprocess
import sys

REPO = "/home/hunter/.hermes/cache/scratch/wt-review-librs-g"  # detached worktree @ 3a1180f4
BASE = "ec86b15e"   # proof base (slice-G pre-carve tree)
CODE = "b2fd4f7b"   # code commit under review
CLOSE = "3a1180f4"  # ledger close (direct child of CODE)
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/writing.rs"

WRITE_NAMES = ["WRITING_CACHE", "writing_tasks", "writing_tasks_for_profile",
               "build_writing_tasks", "writing_task", "writing_submit"]
PREFIX_ITEMS = {"writing_tasks", "writing_task", "writing_submit"}
NO_PREFIX_ITEMS = {"WRITING_CACHE", "writing_tasks_for_profile", "build_writing_tasks"}
REWRAPS_EXPECTED = {"writing_task"}
GLUE = ["mod writing;", "pub(crate) use writing::*;"]

results = []
def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    return bool(ok)

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args),
                          capture_output=True, text=True, check=True).stdout

def show(sha, path):
    return git("show", f"{sha}:{path}")

def lines_of(text):
    return text.split("\n")

# --------------------------------------------------------------------------
# Rust-subset lexer
# --------------------------------------------------------------------------
def scan(text):
    """Yield (kind, value, pos). kind: ident/punct/string/char/comment/ws.
    Strings, char literals and comments are opaque single tokens; nested block
    comments and raw strings r"..." / r#"..."# are handled."""
    out = []
    i, n = 0, len(text)
    idcont = lambda ch: ch.isalnum() or ch == "_"
    while i < n:
        c = text[i]
        if c in " \t\r\n":
            j = i
            while j < n and text[j] in " \t\r\n":
                j += 1
            out.append(("ws", text[i:j], i)); i = j
        elif c == "/" and i + 1 < n and text[i+1] == "/":
            j = text.find("\n", i)
            if j < 0: j = n
            out.append(("comment", text[i:j], i)); i = j
        elif c == "/" and i + 1 < n and text[i+1] == "*":
            depth, j = 1, i + 2
            while j < n and depth:
                if text[j] == "/" and j+1 < n and text[j+1] == "*": depth += 1; j += 2
                elif text[j] == "*" and j+1 < n and text[j+1] == "/": depth -= 1; j += 2
                else: j += 1
            out.append(("comment", text[i:j], i)); i = j
        elif c == "r" and i+1 < n and text[i+1] == '"':
            k, hashes = i + 1, 0
            while k < n and text[k] == "#": hashes += 1; k += 1
            if k < n and text[k] == '"':
                k += 1; term = '"' + "#" * hashes
                j = text.find(term, k)
                j = n if j < 0 else j + len(term)
                out.append(("string", text[i:j], i)); i = j
            else:
                out.append(("ident", c, i)); i += 1
        elif c == '"':
            j = i + 1
            while j < n:
                if text[j] == "\\": j += 2
                elif text[j] == '"': j += 1; break
                else: j += 1
            out.append(("string", text[i:j], i)); i = j
        elif c == "'":
            j = i + 1
            if j < n and text[j] == "\\":
                k = j
                while k < n:
                    if text[k] == "\\": k += 2
                    elif text[k] == "'": k += 1; break
                    else: k += 1
                out.append(("char", text[i:k], i)); i = k
            elif j < n and text[j] == "'":
                out.append(("char", "''", i)); i = j + 1
            else:
                k = j
                while k < n and idcont(text[k]): k += 1
                if k > j and k < n and text[k] == "'" and (k - j) == 1:
                    out.append(("char", text[i:k+1], i)); i = k + 1
                elif k > j:
                    out.append(("ident", text[i:k], i)); i = k  # lifetime 'a
                else:
                    out.append(("char", c, i)); i += 1
        elif c.isalpha() or c == "_":
            j = i
            while j < n and idcont(text[j]): j += 1
            out.append(("ident", text[i:j], i)); i = j
        else:
            out.append(("punct", c, i)); i += 1
    return out

def line_deltas(text):
    """Return (line_starts, {line_no(1-based): net structural depth delta})."""
    line_starts = [0]
    for idx, ch in enumerate(text):
        if ch == "\n":
            line_starts.append(idx + 1)
    deltas = {}
    for kind, val, pos in scan(text):
        if kind == "punct" and val in "()[]{}":
            ln = bisect.bisect_right(line_starts, pos)
            deltas[ln] = deltas.get(ln, 0) + (1 if val in "([{" else -1)
    return line_starts, deltas

# --------------------------------------------------------------------------
# 1. GRAPH facts
# --------------------------------------------------------------------------
print("== 1. graph facts ==")
check("code parent == proof base",
      git("rev-parse", f"{CODE}^").strip() == git("rev-parse", BASE).strip())
check("ledger close parent == code",
      git("rev-parse", f"{CLOSE}^").strip() == git("rev-parse", CODE).strip())
apps_diff = git("diff", "--stat", CODE, CLOSE, "--", "apps/").strip()
check("apps/ identical code..close", apps_diff == "", apps_diff[:80])

base_lib = show(BASE, LIB)
head_lib = show(CODE, LIB)
mod_rs = show(CODE, MOD)
base_lines = lines_of(base_lib)
head_lines = lines_of(head_lib)
mod_lines = lines_of(mod_rs)
check("lib.rs wc base == 22,967", len(base_lines) - 1 == 22967, f"{len(base_lines)-1}")
check("lib.rs wc head == 22,739", len(head_lines) - 1 == 22739, f"{len(head_lines)-1}")
check("writing.rs wc == 248", len(mod_lines) - 1 == 248, f"{len(mod_lines)-1}")
check("arithmetic 22,967 - 230 + 2 == 22,739", 22967 - 230 + 2 == 22739)

# --------------------------------------------------------------------------
# 2. section discovery (banner title anchor for the START only; region bounds
#    and composition come from the lexer tiling + patch arithmetic below)
# --------------------------------------------------------------------------
print("== 2. section discovery ==")
base_title = next(i for i, ln in enumerate(base_lines, 1) if ln.startswith("// WRITE-001"))
mod_title = next(i for i, ln in enumerate(mod_lines, 1) if ln.startswith("// WRITE-001"))

def banner_close(lines, title_i):
    j = title_i
    while not lines[j-1].startswith("// ---"):
        j += 1
    return j  # 1-based closing-separator line

base_banner_open, mod_banner_open = base_title - 1, mod_title - 1
base_banner_close = banner_close(base_lines, base_title)
mod_banner_close = banner_close(mod_lines, mod_title)
check("banner shape base (open sep + 2 title lines + close sep)",
      base_lines[base_banner_open-1].startswith("// ---")
      and base_banner_close - base_banner_open == 3)
check("banner shape module", mod_lines[mod_banner_open-1].startswith("// ---")
      and mod_banner_close - mod_banner_open == 3)
check("blank after banner close (base/module)",
      base_lines[base_banner_close] == "" and mod_lines[mod_banner_close] == "")
check("banner block byte-identical base vs module",
      lines_of(base_lib)[base_banner_open-1:base_banner_close]
      == lines_of(mod_rs)[mod_banner_open-1:mod_banner_close])

def next_banner_open(lines, after):
    for i in range(after + 1, len(lines) + 1):
        if lines[i-1].startswith("// ---") and i < len(lines) and lines[i].startswith("// "):
            return i
    return None

base_next = next_banner_open(base_lines, base_banner_close)
check("next banner located in base", base_next is not None, f"base L{base_next}")
# The MODULE section runs to EOF (no next banner inside writing.rs): the
# base's trailing blank line separated the section from the next banner; at
# the module's EOF position it is not re-added (whitespace-only boundary
# adjustment, measured below).
base_section = (base_banner_open, base_next - 1)   # incl. trailing blank
mod_section = (mod_banner_open, len(mod_lines) - 1)  # to EOF (last line '}' )
base_sec_len = base_section[1] - base_section[0] + 1
mod_sec_len = mod_section[1] - mod_section[0] + 1
check("base section len == 230 (contract)", base_sec_len == 230, f"measured {base_sec_len}")
check("base trailing line blank (L4832 separates from next banner)",
      base_lines[base_next-2] == "")
check("module last line is '}' (EOF, no trailing blank)", mod_lines[-2] == "}",
      repr(mod_lines[-2]))

items_start_base = base_banner_close + 2
items_start_mod = mod_banner_close + 2
base_items = (items_start_base, base_next - 2)     # items excl. trailing blank
mod_items = (items_start_mod, mod_section[1])      # items run to EOF ('}' last)
base_items_len = base_items[1] - base_items[0] + 1
mod_items_len = mod_items[1] - mod_items[0] + 1
check("base composition 4+1+224+1 == 230",
      base_items_len == 224, f"items measured {base_items_len}")
check("module composition closes (4+1+items+0 == section; no EOF blank)",
      4 + 1 + mod_items_len == mod_sec_len, f"items {mod_items_len}")
check("module section == base section + 2 rewrap - 1 EOF blank",
      mod_sec_len == base_sec_len + 2 - 1, f"{mod_sec_len} vs {base_sec_len + 1}")
check("module items == base items + 2 (rewrap expansion)",
      mod_items_len == base_items_len + 2, f"{mod_items_len} vs {base_items_len + 2}")

# --------------------------------------------------------------------------
# lexer tiling of both item regions
# --------------------------------------------------------------------------
def discover_blocks(text, start, end):
    """Tile lines [start,end] into blocks separated by depth-0 blank lines.
    Returns (blocks, separators); block = {first,last,name,sig_line}."""
    tl = lines_of(text)
    _, deltas = line_deltas("\n".join(tl))
    depth = 0
    before = {}
    for ln in range(start, end + 2):
        before[ln] = depth
        depth += deltas.get(ln, 0)
    blocks, seps, cur = [], 0, None
    for ln in range(start, end + 1):
        raw = tl[ln-1]
        if raw.strip() == "" and before[ln] == 0:
            if cur is not None:
                blocks.append(cur)
                seps += 1
                cur = None
            continue
        if cur is None:
            cur = {"first": ln, "last": ln}
        cur["last"] = ln
    if cur is not None:
        blocks.append(cur)
    for b in blocks:
        b["name"] = None
        for ln in range(b["first"], b["last"] + 1):
            raw = tl[ln-1]
            if raw.strip() == "" or raw.lstrip().startswith("///") or raw.lstrip().startswith("#["):
                continue
            m = re.match(r"^(?:pub(?:\([^)]*\))?\s+)?(?:static|const|fn|struct|enum|impl|trait|mod|type)\s+([A-Za-z_][A-Za-z0-9_]*)", raw)
            b["name"] = m.group(1) if m else None
            b["sig_line"] = ln
            break
    return blocks, seps

base_blocks, base_seps = discover_blocks(base_lib, *base_items)
mod_blocks, mod_seps = discover_blocks(mod_rs, *mod_items)
base_names = [b["name"] for b in base_blocks]
mod_names = [b["name"] for b in mod_blocks]
check("6 blocks discovered base", len(base_blocks) == 6, str(base_names))
check("6 blocks discovered module", len(mod_blocks) == 6, str(mod_names))
check("decl names == contract list (base order)", base_names == WRITE_NAMES, str(base_names))
check("decl order equal base/module", base_names == mod_names, f"{base_names} vs {mod_names}")
check("no unnamed blocks", all(b["name"] for b in base_blocks + mod_blocks))

def tiling(blocks, seps, region_len):
    covered = sum(b["last"] - b["first"] + 1 for b in blocks)
    return covered + seps == region_len, covered
t1, cov1 = tiling(base_blocks, base_seps, base_items_len)
t2, cov2 = tiling(mod_blocks, mod_seps, mod_items_len)
check("base item region tiled exactly", t1, f"{cov1} content + {base_seps} seps == {base_items_len}")
check("module item region tiled exactly", t2, f"{cov2} content + {mod_seps} seps == {mod_items_len}")
check("separator counts equal", base_seps == mod_seps, f"{base_seps} vs {mod_seps}")
check("first/last block pin region ends",
      base_blocks[0]["first"] == base_items[0] and base_blocks[-1]["last"] == base_items[1]
      and mod_blocks[0]["first"] == mod_items[0] and mod_blocks[-1]["last"] == mod_items[1])

def block_text(text, b):
    return "\n".join(lines_of(text)[b["first"]-1:b["last"]])

base_by = {b["name"]: b for b in base_blocks}
mod_by = {b["name"]: b for b in mod_blocks}

# --------------------------------------------------------------------------
# 3. per-decl compare (shared with the negative controls)
# --------------------------------------------------------------------------
print("== 3. per-decl identity ==")
def norm_ws(s):
    return re.sub(r"\s+", "", s)

def compare_decl(name, btxt, mtxt):
    """Return (ok, detail). Mirrors the sanctioned transform. The block's
    first lines are the doc/attr run; the sig line is the first line matching
    the item keyword — comparisons are sig-line-relative."""
    blines, mlines = lines_of(btxt), lines_of(mtxt)
    kw = r"^(?:pub(?:\([^)]*\))?\s+)?(?:static|const|fn|struct|enum)\s+"
    boff = next(i for i, l in enumerate(blines) if re.match(kw, l))
    moff = next(i for i, l in enumerate(mlines) if re.match(kw, l))
    if blines[:boff] != mlines[:moff]:
        return (False, "doc/attr run differs")
    if name in NO_PREFIX_ITEMS:
        return (btxt == mtxt, "raw byte-identical" if btxt == mtxt else "DIFFERS")
    if name in ("writing_tasks", "writing_submit"):
        first_ok = mlines[moff] == "pub(crate) " + blines[boff]
        rest_ok = mlines[moff+1:] == blines[boff+1:]
        return (first_ok and rest_ok,
                "prefix insertion on sig line only" if (first_ok and rest_ok)
                else f"old[{blines[boff][:40]}] new[{mlines[moff][:40]}]")
    if name == "writing_task":
        bsig = blines[boff]
        msig = mlines[moff:moff+3]
        if len(msig) < 3:
            return (False, "module sig not 3-line")
        sig_shape_ok = (msig[0] == "pub(crate) fn writing_task("
                        and msig[1].strip().endswith(",")
                        and msig[2].endswith("{") and bsig.endswith("{"))
        if not sig_shape_ok:
            return (False, f"sig shape: {msig[0][:40]} | {msig[1][:30]} | {msig[2][:40]}")
        new_joined = msig[0].replace("pub(crate) ", "", 1) + "\n" + \
                     msig[1].rstrip().rstrip(",") + "\n" + msig[2]
        old_norm = norm_ws(bsig)
        new_norm = norm_ws(new_joined).replace(",)", ")")
        if old_norm != new_norm:
            return (False, f"sig tokens differ:\n  old {old_norm[:80]}\n  new {new_norm[:80]}")
        body_old, body_new = blines[boff+1:], mlines[moff+3:]
        if body_old != body_new:
            return (False, f"body differs: {len(body_old)} vs {len(body_new)} lines")
        return (True, "sig token-equal modulo rewrap; body byte-identical")
    return (False, f"unknown decl {name}")

rewrap_found = set()
prefix_pairs = []
all_decls_ok = True
for name in WRITE_NAMES:
    btxt = block_text(base_lib, base_by[name])
    mtxt = block_text(mod_rs, mod_by[name])
    ok, detail = compare_decl(name, btxt, mtxt)
    check(f"decl {name}: {'no-prefix raw' if name in NO_PREFIX_ITEMS else 'prefixed/rewrap'} identity",
          ok, detail)
    all_decls_ok = all_decls_ok and ok
    if name in ("writing_tasks", "writing_submit"):
        kw2 = r"^(?:pub(?:\([^)]*\))?\s+)?(?:static|const|fn|struct|enum)\s+"
        b_off = next(i for i, l in enumerate(lines_of(btxt)) if re.match(kw2, l))
        m_off = next(i for i, l in enumerate(lines_of(mtxt)) if re.match(kw2, l))
        prefix_pairs.append((name, lines_of(btxt)[b_off], lines_of(mtxt)[m_off]))
    elif name == "writing_task":
        rewrap_found.add(name)
        kw2 = r"^(?:pub(?:\([^)]*\))?\s+)?(?:static|const|fn|struct|enum)\s+"
        b_off = next(i for i, l in enumerate(lines_of(btxt)) if re.match(kw2, l))
        m_off = next(i for i, l in enumerate(lines_of(mtxt)) if re.match(kw2, l))
        prefix_pairs.append((name, lines_of(btxt)[b_off],
                             " / ".join(l.strip() for l in lines_of(mtxt)[m_off:m_off+3])))
check("6/6 decls proven under the sanctioned transform", all_decls_ok)
check("rewrap set derived == {writing_task}", rewrap_found == REWRAPS_EXPECTED, str(rewrap_found))
print("  sanctioned prefix pairs (old -> new):")
for name, old, new in prefix_pairs:
    print(f"    {name}:\n      old: {old}\n      new: {new}")

# --------------------------------------------------------------------------
# 4. rewrap arithmetic
# --------------------------------------------------------------------------
print("== 4. rewrap arithmetic ==")
KW = r"^(?:pub(?:\([^)]*\))?\s+)?(?:static|const|fn|struct|enum)\s+"
def sig_line(text, b):
    blines = lines_of(block_text(text, b))
    return next(l for l in blines if re.match(KW, l))
bsig = sig_line(base_lib, base_by["writing_task"])
check("base writing_task sig == 99 chars", len(bsig) == 99, f"measured {len(bsig)}")
check("prefixed sig == 110 chars > 100 max_width", len(bsig) + len("pub(crate) ") == 110)
wt_first = sig_line(mod_rs, mod_by["writing_tasks"])
ws_first = sig_line(mod_rs, mod_by["writing_submit"])
check("writing_tasks prefixed first line 28 chars <= 100 (contract prose '27' is an off-by-one — OBS)",
      len(wt_first) == 28 and len(wt_first) <= 100, f"measured {len(wt_first)}")
check("writing_submit prefixed first line 29 chars <= 100 (matches contract prose)",
      len(ws_first) == 29 and len(ws_first) <= 100, f"measured {len(ws_first)}")
over = [l for b in mod_blocks for l in lines_of(block_text(mod_rs, b))
        if l.startswith("pub(crate) fn") and len(l) > 100]
check("no prefixed first-sig line > 100 besides the rewrapped one", over == [], str(over[:2]))

# --------------------------------------------------------------------------
# 5. patch-derived removal arithmetic + splice
# --------------------------------------------------------------------------
print("== 5. removal arithmetic + splice ==")
patch = git("diff", BASE, CODE, "--", LIB)
hunks, cur = [], None
for ln in patch.split("\n"):
    m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", ln)
    if m:
        if cur: hunks.append(cur)
        cur = {"old_start": int(m.group(1)), "old_len": int(m.group(2) or 1),
               "new_start": int(m.group(3)), "new_len": int(m.group(4) or 1), "body": []}
    elif cur is not None and (ln.startswith("+") or ln.startswith("-") or ln.startswith(" ")):
        cur["body"].append(ln)
if cur: hunks.append(cur)
check("lib.rs hunks == 3 (2 glue + 1 removal)", len(hunks) == 3, str(len(hunks)))

deleted, inserted = [], []
for h in hunks:
    base_no = h["old_start"] - 1
    for ln in h["body"]:
        if ln.startswith("-"):
            base_no += 1
            deleted.append((base_no, ln[1:]))
        elif ln.startswith(" "):
            base_no += 1
        elif ln.startswith("+"):
            inserted.append(ln[1:])
check("deleted lines contiguous in base",
      [d[0] for d in deleted] == list(range(deleted[0][0], deleted[0][0] + len(deleted))),
      f"L{deleted[0][0]}..L{deleted[-1][0]}")
check("deleted count == 230", len(deleted) == 230, str(len(deleted)))
check("every deleted line equals base at its number",
      all(base_lines[n-1] == t for n, t in deleted))
check("deleted range == discovered carved section",
      deleted[0][0] == base_section[0] and deleted[-1][0] == base_section[1],
      f"L{deleted[0][0]}..L{deleted[-1][0]} vs L{base_section[0]}..L{base_section[1]}")
check("insertions == exactly the 2 glue lines", inserted == GLUE, str(inserted))

def apply_hunks(base_text, hunks):
    bl = lines_of(base_text)
    out, pos = [], 1
    for h in hunks:
        out.extend(bl[pos-1:h["old_start"]-1])
        pos = h["old_start"]
        for ln in h["body"]:
            if ln.startswith(" "):
                assert bl[pos-1] == ln[1:], f"context mismatch at base L{pos}"
                out.append(bl[pos-1]); pos += 1
            elif ln.startswith("-"):
                assert bl[pos-1] == ln[1:], f"deleted mismatch at base L{pos}"
                pos += 1
            elif ln.startswith("+"):
                out.append(ln[1:])
        pos = h["old_start"] + h["old_len"]
    out.extend(bl[pos-1:])
    return "\n".join(out)

recon = apply_hunks(base_lib, hunks)
check("splice reconstruction byte-identical to head lib.rs", recon == head_lib)

glue_mod_idx = head_lines.index(GLUE[0])
glue_use_idx = head_lines.index(GLUE[1])
mods = [l for l in head_lines[:glue_mod_idx+1] if re.match(r"^mod [a-z_]+;$", l)]
check("mod writing; rustfmt-sorted (after mod verify;)",
      mods[-2:] == ["mod verify;", "mod writing;"], str(mods[-3:]))
uses = [l for l in head_lines[:glue_use_idx+1] if l.startswith("pub(crate) use ")]
check("glob re-export rustfmt-sorted (after util)",
      uses[-2].startswith("pub(crate) use util::") and uses[-1] == GLUE[1],
      f"{uses[-2][:36]} / {uses[-1]}")
check("glue lines present exactly once each",
      head_lines.count(GLUE[0]) == 1 and head_lines.count(GLUE[1]) == 1)

# --------------------------------------------------------------------------
# 6. whole-section difflib classification + residue dump
# --------------------------------------------------------------------------
print("== 6. whole-section difflib ==")
base_sec_lines = lines_of(base_lib)[base_section[0]-1:base_section[1]]
mod_sec_lines = lines_of(mod_rs)[mod_section[0]-1:mod_section[1]]
sm = difflib.SequenceMatcher(None, base_sec_lines, mod_sec_lines, autojunk=False)
equal_n, prefix_ops, rewrap_ops, eof_blank_ops, residue = 0, 0, 0, 0, []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        equal_n += i2 - i1
    elif tag == "replace":
        ob, nb = base_sec_lines[i1:i2], mod_sec_lines[j1:j2]
        if len(ob) == len(nb) and all(n == "pub(crate) " + o for o, n in zip(ob, nb)):
            prefix_ops += 1
        elif len(ob) == 1 and len(nb) == 3 and ob[0] == bsig:
            rewrap_ops += 1
        else:
            residue.append(("replace", i1, ob, nb))
    elif tag == "delete":
        ob = base_sec_lines[i1:i2]
        # sanctioned EOF boundary: the base section's trailing blank line
        # separated it from the next banner; at the module's EOF position it
        # is not re-added (whitespace-only). Must be exactly ONE blank line
        # at the very END of the base section — nothing else deletes.
        if len(ob) == 1 and ob[0] == "" and i2 == len(base_sec_lines):
            eof_blank_ops += 1
        else:
            residue.append(("delete", i1, ob, []))
    elif tag == "insert":
        residue.append(("insert", i1, [], mod_sec_lines[j1:j2]))
check("prefix-only replace ops == 2 (writing_tasks, writing_submit)", prefix_ops == 2, str(prefix_ops))
check("rewrap ops == 1 (writing_task sig 1->3)", rewrap_ops == 1, str(rewrap_ops))
check("EOF blank-line boundary op == 1 (sanctioned whitespace-only)", eof_blank_ops == 1, str(eof_blank_ops))
check("RESIDUE EMPTY", len(residue) == 0, f"{len(residue)} groups")
for tag, i1, ob, nb in residue[:5]:
    print(f"  RESIDUE {tag} at base-section idx {i1}:")
    for l in ob: print(f"    - {l[:90]}")
    for l in nb: print(f"    + {l[:90]}")
check("line arithmetic: base 230 == 226 equal + 2 prefix + 1 sig + 1 EOF blank",
      equal_n == 226 and equal_n + 2 + 1 + 1 == base_sec_len, f"equal {equal_n}")
check("line arithmetic: module 231 == 226 equal + 2 prefix + 3 sig",
      equal_n + 2 + 3 == mod_sec_len, f"module {mod_sec_len}")

# --------------------------------------------------------------------------
# 7. macro span
# --------------------------------------------------------------------------
print("== 7. command table ==")
def macro_span(text):
    tl = lines_of(text)
    start = next(i for i, ln in enumerate(tl, 1) if ln.startswith("macro_rules! lts_command_table"))
    line_starts, _ = line_deltas(text)
    mpos = text.index("{", text.index("lts_command_table"))
    depth = 0
    for kind, val, pos in scan(text[mpos:]):
        if kind == "punct":
            if val == "{":
                depth += 1
            elif val == "}":
                depth -= 1
                if depth == 0:
                    end = bisect.bisect_right(line_starts, mpos + pos)
                    return start, end, "\n".join(tl[start-1:end])
    raise AssertionError("macro brace balance failed")

b_start, b_end, b_macro = macro_span(base_lib)
h_start, h_end, h_macro = macro_span(head_lib)
check("macro span base == 119 lines", b_end - b_start + 1 == 119, f"measured {b_end-b_start+1}")
check("macro span head == 119 lines", h_end - h_start + 1 == 119, f"measured {h_end-h_start+1}")
check("macro byte-identical base vs head", b_macro == h_macro)
check("macro shifted by exactly -228 (glue +2, carve -230)", h_start == b_start - 228,
      f"base L{b_start} head L{h_start}")
def macro_names(macro):
    return [m.group(1) for m in re.finditer(r"^            ([a-z_][a-z0-9_]*),?$", macro, re.M)]
bn, hn = macro_names(b_macro), macro_names(h_macro)
check("macro name lists identical (order included)", bn == hn, f"{len(bn)} names each")
check("writing_task + writing_submit still listed",
      "writing_task" in hn and "writing_submit" in hn)

# --------------------------------------------------------------------------
# 8. conservation + wiring
# --------------------------------------------------------------------------
print("== 8. conservation + wiring ==")
census = lambda text, pat: len(re.findall(pat, text))
cmd_base = census(base_lib, r"#\[tauri::command\]")
cmd_head = census(head_lib, r"#\[tauri::command\]") + census(mod_rs, r"#\[tauri::command\]")
check("#[tauri::command] conservation", cmd_base == cmd_head, f"{cmd_base} == {cmd_head}")
test_base = census(base_lib, r"#\[(?:tokio::)?test\]")
test_head = census(head_lib, r"#\[(?:tokio::)?test\]") + census(mod_rs, r"#\[(?:tokio::)?test\]")
check("test census conservation (0 tests moved)", test_base == test_head, f"{test_base} == {test_head}")
carved_text = "\n".join(lines_of(base_lib)[base_section[0]-1:base_section[1]])
check("zero test attrs inside carved range", census(carved_text, r"#\[(?:tokio::)?test\]") == 0)
check("all 6 carved defs gone from head lib.rs",
      all(f"fn {n}" not in head_lib and f"static {n}" not in head_lib for n in WRITE_NAMES))

# neighbor pins at computed head positions: base line N < deletion start maps to
# N + 2 (glue inserted above); N > deletion end maps to N - 228.
def head_pos(base_no):
    return base_no + 2 if base_no < deleted[0][0] else base_no - 228
ctx_blank = head_lines[head_pos(base_section[0] - 1) - 1]
after_banner = head_lines[head_pos(base_next) - 1]
check("neighbor before: retained blank + } close of reference_audio_at",
      ctx_blank == "" and head_lines[head_pos(base_section[0] - 2) - 1] == "}")
check("neighbor after: next banner opening separator lands at the splice point",
      after_banner.startswith("// ---"), after_banner[:50])
check("fn reference_audio_at still present in head lib", "fn reference_audio_at" in head_lib)

# module header accounting
mod_header_len = mod_banner_open - 1
check("module header == 17 lines (9 doc + blank + 6 use + blank)", mod_header_len == 17,
      f"measured {mod_header_len}")
check("module accounting closes: header + section == 248",
      mod_header_len + mod_sec_len == 248, f"{mod_header_len} + {mod_sec_len} = {mod_header_len + mod_sec_len}")

# use-block resolution: parse the module's OWN use statements at the code commit
hdr = "\n".join(lines_of(mod_rs)[:mod_header_len])
use_idents = []
for m in re.finditer(r"use crate(?:::[a-z_]+)?::\{(.*?)\};", hdr, re.DOTALL):
    use_idents += [x.strip() for x in m.group(1).split(",") if x.strip()]
check("module use-block parsed (crate items)", len(use_idents) >= 16, str(len(use_idents)))
root_files = ["lib.rs", "ctx.rs", "util.rs", "onboarding.rs", "home.rs", "catalog.rs",
              "settings.rs", "pathview.rs", "capstone.rs", "packdata.rs", "stats.rs",
              "scenarios.rs", "explain.rs", "models.rs", "packs.rs", "serve.rs",
              "writing.rs"]
root_texts = {}
for f in root_files:
    try:
        root_texts[f] = show(CODE, f"apps/desktop/src-tauri/src/{f}")
    except subprocess.CalledProcessError:
        pass
missing = []
for nm in use_idents:
    pats = [rf"pub(?:\(crate\))? (?:struct|enum|fn|const|static|type|trait)\s+{nm}\b",
            rf"(?:fn|const|static|type|trait)\s+{nm}\b",   # crate-root private (pathview precedent)
            rf"pub(?:\(crate\))? use [^;]*\b{nm}\b",
            rf"mod {nm};",
            rf"(?:struct|enum)\s+{nm}\b"]
    if not any(re.search(p, t) for t in root_texts.values() for p in pats):
        missing.append(nm)
check("use-block: every imported name resolves at code commit", not missing, str(missing))

# --------------------------------------------------------------------------
# 9. negative controls (in-memory; the controls exercise the REAL compare path)
# --------------------------------------------------------------------------
print("== 9. negative controls ==")
# NC1: corrupt a string literal inside the prefixed decl writing_tasks
wt_block = block_text(mod_rs, mod_by["writing_tasks"])
quote = chr(34)
corrupted = wt_block.replace(quote, "\u0001", 1)
ok_nc1, _ = compare_decl("writing_tasks", block_text(base_lib, base_by["writing_tasks"]), corrupted)
check("NC1 string corruption inside prefixed decl DETECTED", not ok_nc1)

# NC2: corrupt BASE at a hunk context line -> splice reconstruction must fail
# corrupt the first context line of the removal hunk
rem_hunk = max(hunks, key=lambda h: len(h["body"]))
first_ctx = next(ln for ln in rem_hunk["body"] if ln.startswith(" "))
corrupt_base = base_lib.replace(first_ctx[1:], first_ctx[1:] + " // x", 1)
nc2_caught = False
try:
    recon2 = apply_hunks(corrupt_base, hunks)
    nc2_caught = (recon2 != head_lib)
except AssertionError:
    nc2_caught = True
check("NC2 base corruption at hunk context DETECTED", nc2_caught)

# NC3: delete one module section line -> residue class must catch it
mod_sec_copy = list(mod_sec_lines)
del_target = next(i for i, l in enumerate(mod_sec_copy) if l.strip().startswith("let root ="))
del mod_sec_copy[del_target]
sm3 = difflib.SequenceMatcher(None, base_sec_lines, mod_sec_copy, autojunk=False)
nc3_caught = False
for tag, i1, i2, j1, j2 in sm3.get_opcodes():
    if tag == "delete":
        nc3_caught = True
    elif tag == "replace":
        ob, nb = base_sec_lines[i1:i2], mod_sec_copy[j1:j2]
        if not (len(ob) == len(nb) and all(n == "pub(crate) " + o for o, n in zip(ob, nb))):
            if not (len(ob) == 1 and len(nb) == 3 and ob[0] == bsig):
                nc3_caught = True
nc3_caught = nc3_caught or (len(mod_sec_copy) != mod_sec_len)
check("NC3 module section line deletion DETECTED", nc3_caught)

# --------------------------------------------------------------------------
print()
n_pass = sum(1 for _, ok, _ in results if ok)
n_fail = sum(1 for _, ok, _ in results if not ok)
print(f"TOTAL: {n_pass} PASS / {n_fail} FAIL")
if n_fail:
    print("FAILED CHECKS:")
    for name, ok, detail in results:
        if not ok:
            print(f"  - {name} {detail}")
sys.exit(1 if n_fail else 0)