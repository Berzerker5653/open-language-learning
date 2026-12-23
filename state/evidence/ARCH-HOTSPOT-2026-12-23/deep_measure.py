#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-23 — candidate deep-measure: exact byte census for the
four NEW families the dup_probe surfaced. Run from repo root."""
import glob
import re

def read(p):
    return open(p).read()

print("=== (a) WRITE_COMMANDS const census across journeys ===")
files = sorted(set(glob.glob("apps/desktop/src/**/*.ts", recursive=True)
                   + glob.glob("apps/desktop/src/**/*.tsx", recursive=True)))
copies = {}
for path in files:
    src = read(path)
    m = re.search(r"^(const WRITE_COMMANDS = \[.*?^\];)", src, re.M | re.S)
    if m:
        copies[path] = m.group(1)
print("files declaring WRITE_COMMANDS:", len(copies))
base = None
for path, text in copies.items():
    if base is None:
        base = (path, text)
        print("  anchor:", path, "sha-len", len(text))
    else:
        print("  ", path, "EXACT == anchor" if text == base[1] else "DIFFERS")
        if text != base[1]:
            import difflib
            for ln in difflib.unified_diff(base[1].split(chr(10)), text.split(chr(10)), lineterm=""):
                print("    " + ln)

print()
print("=== (b) collectButtons/childNodes helper census ===")
helper_copies = {}
for path in files:
    src = read(path)
    i = src.find("function childNodes(")
    j = src.find("function collectButtons(")
    if i != -1 and j != -1:
        end = src.find("function ", src.find("collectButtons(node: ReactNode, out: ReactElement[] = []): ReactElement[] {", j) + 10)
        # find end of collectButtons body by brace matching from j
        k = src.index("{", j)
        depth = 0
        for idx in range(k, len(src)):
            if src[idx] == "{":
                depth += 1
            elif src[idx] == "}":
                depth -= 1
                if depth == 0:
                    end = idx + 1
                    break
        block = src[i:end]
        line = src[:i].count(chr(10)) + 1
        helper_copies[path] = (line, block)
print("files with both helpers:", len(helper_copies))
items = list(helper_copies.items())
anchor_path, (anchor_line, anchor_block) = items[0]
print("  anchor:", anchor_path + ":" + str(anchor_line), "chars", len(anchor_block))
for path, (line, block) in items[1:]:
    print("  ", path + ":" + str(line), "EXACT == anchor" if block == anchor_block else "DIFFERS")
    if block != anchor_block:
        import difflib
        for ln in difflib.unified_diff(anchor_block.split(chr(10)), block.split(chr(10)), lineterm=""):
            print("    " + ln)

print()
print("=== (c) onboarding props-fixture divergence map ===")
# capture the object-literal block starting at the first 'packs: [' or 'selectedPack: null' anchor per test file
targets = ["apps/desktop/src/onboarding.test.tsx",
           "apps/desktop/src/onboard-feel.test.tsx",
           "apps/desktop/src/a11y.test.tsx"]
for path in targets:
    src = read(path)
    i = src.find("selectedPack: null,")
    if i == -1:
        i = src.find("selectedPack:")
    # backtrack to the enclosing object open and forward to close is noisy; just show +/- 40 lines with markers
    lines = src.splitlines()
    ln = src[:i].count(chr(10)) + 1
    print("---", path + ":" + str(ln), "---")

# exact diff between onboarding.test and onboard-feel blocks
def grab(path, start_marker, nlines):
    lines = read(path).splitlines()
    for i, l in enumerate(lines):
        if start_marker in l:
            return lines[i:i + nlines]
    return None

a = grab("apps/desktop/src/onboarding.test.tsx", "selectedPack: null,", 40)
b = grab("apps/desktop/src/onboard-feel.test.tsx", "selectedPack: null,", 40)
c = grab("apps/desktop/src/a11y.test.tsx", "selectedPack: null,", 40)
import difflib
print("--- a11y vs onboarding (first 40 lines from selectedPack) ---")
for ln in difflib.unified_diff(a, b, "onboarding.test", "onboard-feel", lineterm=""):
    print(ln)
print("--- c block first 45 lines ---")
for ln in c[:45]:
    print(ln)

print()
print("=== (d) cycle edges ===")
for path in ["apps/desktop/src/home.tsx", "apps/desktop/src/goal-map.tsx", "apps/desktop/src/path-view.tsx"]:
    src = read(path)
    d = path.rsplit("/", 1)[0]
    for m in re.finditer(r"from\s+\"(\./[^\"]+|\.\./[^\"]+)\"", src):
        print(path, "->", m.group(1))
    # what names
    for m in re.finditer(r"import\s+(?:type\s+)?\{([^}]*)\}\s+from\s+\"(\./[^\"]+|\.\./[^\"]+)\"", src):
        names = ", ".join(x.strip() for x in m.group(1).split(",") if x.strip())
        print("   names from", m.group(2), ":", names)
