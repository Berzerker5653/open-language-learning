#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-25 fold proof: run as

    python3 verify_write_commands_fold.py <base-sha>

Proves, exit 0 = PASS:
  a) the WRITE_COMMANDS block in the CURRENT harness.tsx (minus the declared
     `export ` prefix transform) is byte-identical to the block extracted
     from BOTH journey files at <base-sha> (git blobs — the base tree, not
     the working tree);
  b) zero residual local declarations: exactly one `const WRITE_COMMANDS`
     exists under apps/desktop/src and it lives in harness.tsx;
  c) both journeys import the symbol from ./harness and still carry their
     two usage sites each (exact count).
Declared transform set (exhausts the diff, per the notes contract):
  1. the `const` line gains the `export ` prefix;
  2. the two per-file 2-line doc comments (differing only in the named flow)
     collapse into one generalized doc comment above the export — doc
     comments are declaration-site prose and are outside the compared block
     (compared span: `const WRITE_COMMANDS = [` through `];`).
Negative control (in-memory, never on disk): mutating one entry of the
harness copy must redden check (a) — reported as `negcontrol OK/FAIL`.
"""

import hashlib
import re
import subprocess
import sys

BASE = sys.argv[1]
FS = "apps/desktop/src/journeys/free-speaking.journey.tsx"
FW = "apps/desktop/src/journeys/free-writing.journey.tsx"
HA = "apps/desktop/src/journeys/harness.tsx"
NL = chr(10)


def block(lines, decl):
    si = next(i for i, l in enumerate(lines) if l.startswith(decl))
    ei = next(i for i in range(si, len(lines)) if lines[i].rstrip() == "];")
    return lines[si : ei + 1]


def git_show(sha, path):
    out = subprocess.run(
        ["git", "-C", "/home/hunter/game-dev/LTS", "show", f"{sha}:{path}"],
        capture_output=True, text=True, check=True).stdout
    return out.split(NL)


def ripgrep(pattern):
    out = subprocess.run(
        ["git", "-C", "/home/hunter/game-dev/LTS", "grep", "-n", "-F", pattern,
         "--", "apps/desktop/src"],
        capture_output=True, text=True)
    return [l for l in out.stdout.split(NL) if l.strip()]


fails = []
fs_base = block(git_show(BASE, FS), "const WRITE_COMMANDS = [")
fw_base = block(git_show(BASE, FW), "const WRITE_COMMANDS = [")
print(f"base blocks: free-speaking {len(fs_base)} lines sha256 "
      f"{hashlib.sha256((NL.join(fs_base) + NL).encode()).hexdigest()[:16]}, "
      f"free-writing {len(fw_base)} lines sha256 "
      f"{hashlib.sha256((NL.join(fw_base) + NL).encode()).hexdigest()[:16]}")
if fs_base != fw_base:
    fails.append("a0: base copies byte-DIFFERENT — nothing was deduped")

with open("/home/hunter/game-dev/LTS/" + HA) as f:
    ha_tip = f.read().split(NL)
ha_block = block(ha_tip, "export const WRITE_COMMANDS = [")
ha_cmp = [ha_block[0][len("export "):]] + ha_block[1:]
print(f"tip harness block: {len(ha_block)} lines, stripped sha256 "
      f"{hashlib.sha256((NL.join(ha_cmp) + NL).encode()).hexdigest()[:16]}")
if ha_cmp != fs_base:
    fails.append("a1: tip harness block NOT byte-identical to free-speaking base")
if ha_cmp != fw_base:
    fails.append("a2: tip harness block NOT byte-identical to free-writing base")

decls = ripgrep("const WRITE_COMMANDS = [")
decls_ha = [d for d in decls if d.split(":")[0].endswith("harness.tsx")]
if len(decls) != 1 or len(decls_ha) != 1:
    fails.append(f"b: residual declarations {decls}")

for path in (FS, FW):
    tip = open("/home/hunter/game-dev/LTS/" + path).read()
    # the ./harness import may be prettier-wrapped across lines
    m = re.search(r'import \{([^}]*)\} from "\./harness";', tip)
    imp = m.group(0) if m else ""
    if "WRITE_COMMANDS" not in imp:
        fails.append(f"c1: {path} does not import WRITE_COMMANDS from ./harness")
    uses = tip.count("WRITE_COMMANDS.includes(c.cmd)")
    if uses != 2:
        fails.append(f"c2: {path} usage sites = {uses}, expected 2")

mut = list(ha_cmp)
mut[1] = mut[1].replace("practice_submit", "practice_submit_TAMPERED")
neg = (mut != fs_base)
print(f"negcontrol {'OK' if neg else 'FAIL'}: single-entry tamper of the "
      f"harness copy {'reddens' if neg else 'does NOT redden'} the byte check")

print(f"{'FAIL' if fails else 'PASS'} ({len(fails)} problem(s))")
for f in fails:
    print(" -", f)
sys.exit(1 if fails else 0)
