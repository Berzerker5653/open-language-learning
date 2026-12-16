#!/usr/bin/env python3
"""F-1 census: which engine command wrappers can wrap a bare `no active language
pack` error. Maps every `ok_or("no active language pack")` to its enclosing fn,
then every `format!("<cmd> failed: {e}")` wrapper to the token-emitting fns
reachable in its window. Read-only over apps/desktop/src-tauri/src/lib.rs."""
import re
import subprocess

src = subprocess.run(
    ["git", "show", "da72d903:apps/desktop/src-tauri/src/lib.rs"],
    cwd="/home/hunter/game-dev/LTS", capture_output=True, text=True, check=True).stdout
lines = src.splitlines()
fn_re = re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z0-9_]+)")
enc, cur = [], "<toplevel>"
for line in lines:
    m = fn_re.match(line)
    if m:
        cur = m.group(1)
    enc.append(cur)
token_fns = {enc[i - 1] for i, l in enumerate(lines, 1) if 'ok_or("no active language pack")' in l}
print(f"functions emitting the bare token: {len(token_fns)}")
hits = []
for i, l in enumerate(lines, 1):
    m = re.search(r'format!\("([a-z0-9-]+) failed: \{e\}"\)', l)
    if not m:
        continue
    window = "\n".join(lines[max(0, i - 14):i + 2])
    inner = [c for c in re.findall(r"\b([a-z_][a-z0-9_]+)\s*\(", window) if c in token_fns]
    if inner:
        hits.append((i, m.group(1), sorted(set(inner))))
print(f"wrappers that can wrap it: {len(hits)}")
for line, cmd, fns in hits:
    print(f"  lib.rs:{line}  {cmd}  <- {', '.join(fns)}")
