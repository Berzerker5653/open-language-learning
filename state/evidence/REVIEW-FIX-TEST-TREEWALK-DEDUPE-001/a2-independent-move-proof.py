import hashlib
import json
import os
import subprocess
import sys

NL = chr(10)
TAB = chr(9)
TARGETS = {"childNodes", "collectButtons"}
BASE = sys.argv[1]
TIP = sys.argv[2]
REPO = "/home/hunter/game-dev/LTS"


def read(root, rel):
    if os.path.isdir(root):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as handle:
            return handle.read()
    return subprocess.check_output(
        ["git", "-C", REPO, "show", root + ":" + rel], text=True
    )


def mask_source(text):
    chars = list(text)
    masked = list(text)
    i = 0
    n = len(text)
    while i < n:
        if text.startswith("//", i):
            end = text.find(NL, i)
            if end < 0:
                end = n
            for j in range(i, end):
                masked[j] = " "
            i = end
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            for j in range(i, end):
                if text[j] != NL:
                    masked[j] = " "
            i = end
            continue
        ch = text[i]
        if ch in ("\"", "'", "`"):
            quote = ch
            masked[i] = " "
            i += 1
            while i < n:
                if text[i] == "\\":
                    masked[i] = " "
                    if i + 1 < n:
                        if text[i + 1] != NL:
                            masked[i + 1] = " "
                        i += 2
                    else:
                        i += 1
                    continue
                if text[i] == quote:
                    masked[i] = " "
                    i += 1
                    break
                if text[i] != NL:
                    masked[i] = " "
                i += 1
            continue
        i += 1
    return "".join(masked)


def is_ident(ch):
    return ch.isalnum() or ch in ("_", "$")


def tokens(text):
    masked = mask_source(text)
    result = []
    i = 0
    n = len(text)
    while i < n:
        if text[i].isspace():
            i += 1
            continue
        if text.startswith("//", i):
            end = text.find(NL, i)
            i = n if end < 0 else end
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = n if end < 0 else end + 2
            continue
        ch = text[i]
        if ch in ("\"", "'", "`"):
            quote = ch
            start = i
            i += 1
            while i < n:
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            result.append(text[start:i])
            continue
        if is_ident(ch):
            start = i
            i += 1
            while i < n and is_ident(text[i]):
                i += 1
            result.append(text[start:i])
            continue
        result.append(ch)
        i += 1
    return result


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def token_sha(text):
    return sha(json.dumps(tokens(text), ensure_ascii=False, separators=(",", ":")))


def line_number(text, pos):
    return text.count(NL, 0, pos) + 1


def declarations(text):
    masked = mask_source(text)
    found = []
    offset = 0
    for line in text.splitlines(keepends=True):
        code = masked[offset:offset + len(line)].rstrip(NL)
        stripped = code.lstrip(" " + TAB)
        if stripped.startswith("export "):
            stripped = stripped[len("export "):]
        if stripped.startswith("function "):
            rest = stripped[len("function "):]
            if "(" in rest:
                name = rest.split("(", 1)[0].strip()
                if name and all(is_ident(ch) for ch in name):
                    line_start = offset
                    if code.lstrip(" " + TAB).startswith("export "):
                        function_pos = offset + code.find("function")
                    else:
                        function_pos = offset + len(code) - len(code.lstrip(" " + TAB))
                    paren = masked.find("(", function_pos)
                    if paren >= 0:
                        depth = 0
                        close_paren = -1
                        for pos in range(paren, len(masked)):
                            if masked[pos] == "(":
                                depth += 1
                            elif masked[pos] == ")":
                                depth -= 1
                                if depth == 0:
                                    close_paren = pos
                                    break
                        if close_paren >= 0:
                            body = masked.find("{", close_paren + 1)
                            if body >= 0:
                                brace_depth = 0
                                close_brace = -1
                                for pos in range(body, len(masked)):
                                    if masked[pos] == "{":
                                        brace_depth += 1
                                    elif masked[pos] == "}":
                                        brace_depth -= 1
                                        if brace_depth == 0:
                                            close_brace = pos
                                            break
                                if close_brace >= 0:
                                    found.append({
                                        "name": name,
                                        "start": line_start,
                                        "end": close_brace + 1,
                                        "startLine": line_number(text, line_start),
                                        "endLine": line_number(text, close_brace + 1),
                                        "text": text[line_start:close_brace + 1],
                                    })
        offset += len(line)
    return found


def dedent_two(text):
    output = []
    for line in text.split(NL):
        if all(ch in (" ", TAB) for ch in line):
            output.append(line)
            continue
        if not line.startswith("  "):
            raise ValueError("home line lacks declared two-space indent: " + repr(line))
        output.append(line[2:])
    return NL.join(output)


def without_export(text):
    if not text.startswith("export function "):
        raise ValueError("tip declaration lacks export prefix")
    return text[len("export "):]


def fail(message):
    print("REVIEW_PROOF_FAIL: " + message)
    sys.exit(1)


def tracked_sources(root):
    if os.path.isdir(root):
        listing = subprocess.check_output(["git", "-C", root, "ls-files"], text=True)
    else:
        listing = subprocess.check_output(["git", "-C", REPO, "ls-tree", "-r", "--name-only", root], text=True)
    return [rel for rel in listing.split(NL) if rel.endswith(".ts") or rel.endswith(".tsx")]


onboarding_rel = "apps/desktop/src/onboarding.test.tsx"
home_rel = "apps/desktop/src/home.test.tsx"
helper_rel = "apps/desktop/src/test-tree-walk.ts"
onboarding_text = read(BASE, onboarding_rel)
home_text = read(BASE, home_rel)
helper_text = read(TIP, helper_rel)
onboarding_spans = [item for item in declarations(onboarding_text) if item["name"] in TARGETS]
home_spans = [item for item in declarations(home_text) if item["name"] in TARGETS]
helper_spans = [item for item in declarations(helper_text) if item["name"] in TARGETS]
if len(onboarding_spans) != 2 or len(home_spans) != 2 or len(helper_spans) != 2:
    fail("expected two named functions in each reviewed file")

ob_by = {item["name"]: item for item in onboarding_spans}
hb_by = {item["name"]: item for item in home_spans}
ht_by = {item["name"]: item for item in helper_spans}
for name in sorted(TARGETS):
    ob = ob_by[name]
    hb = hb_by[name]
    ht = ht_by[name]
    normalized = {
        "onboarding": ob["text"],
        "home": dedent_two(hb["text"]),
        "tip": without_export(ht["text"]),
    }
    if normalized["onboarding"] != normalized["home"]:
        fail(name + ": onboarding and dedented home bytes differ")
    if normalized["onboarding"] != normalized["tip"]:
        fail(name + ": base and tip bytes differ after declared transforms")
    token_hashes = [token_sha(value) for value in normalized.values()]
    if len(set(token_hashes)) != 1:
        fail(name + ": token streams differ")
    print(json.dumps({
        "function": name,
        "onboardingSpan": [ob["startLine"], ob["endLine"]],
        "homeSpan": [hb["startLine"], hb["endLine"]],
        "tipSpan": [ht["startLine"], ht["endLine"]],
        "rawLengths": [len(ob["text"]), len(hb["text"]), len(ht["text"])],
        "normalizedLength": len(normalized["onboarding"]),
        "normalizedSha256": sha(normalized["onboarding"]),
        "tokenSha256": token_hashes[0],
        "transforms": ["home: remove exactly two leading spaces from each nonblank line", "tip: remove one export prefix"],
    }, sort_keys=True))

ob_pair = sorted(onboarding_spans, key=lambda item: item["start"])
hb_pair = sorted(home_spans, key=lambda item: item["start"])
ob_pair_text = onboarding_text[ob_pair[0]["start"]:ob_pair[-1]["end"]]
hb_pair_text = home_text[hb_pair[0]["start"]:hb_pair[-1]["end"]]
normalized_home_pair = dedent_two(hb_pair_text)
tip_pair_text = without_export(ht_by["childNodes"]["text"]) + NL + NL + without_export(ht_by["collectButtons"]["text"])
if ob_pair_text != normalized_home_pair or ob_pair_text != tip_pair_text:
    fail("combined base/tip pair bytes differ after declared transforms")
print(json.dumps({
    "combinedPair": {
        "rawLengths": [len(ob_pair_text), len(hb_pair_text), len(tip_pair_text)],
        "rawSha256": [sha(ob_pair_text), sha(hb_pair_text), sha(tip_pair_text)],
        "normalizedLength": len(ob_pair_text),
        "normalizedSha256": sha(ob_pair_text),
    }
}, sort_keys=True))
if [ob_pair[0]["startLine"], ob_pair[-1]["endLine"]] != [62, 80]:
    fail("onboarding combined span is not the declared 62-80")
if [hb_pair[0]["startLine"], hb_pair[-1]["endLine"]] != [353, 371]:
    fail("home combined span is not the declared 353-371")
print(json.dumps({"combinedBaseSpans": {"onboarding": [62, 80], "home": [353, 371]}}))

census = []
for rel in tracked_sources(BASE):
    text = read(BASE, rel)
    for item in declarations(text):
        if item["name"] in TARGETS:
            census.append({"file": rel, "function": item["name"], "span": [item["startLine"], item["endLine"]]})
files = sorted({item["file"] for item in census})
if len(census) != 4 or len(files) != 2:
    fail("base declaration census is not exactly two files/four functions: " + json.dumps(census))
print(json.dumps({"baseDeclarationCensus": census, "declaringFiles": files}, sort_keys=True))

imports = []
for rel in tracked_sources(TIP):
    text = read(TIP, rel)
    masked = mask_source(text)
    offset = 0
    for line in text.splitlines(keepends=True):
        code = masked[offset:offset + len(line)].lstrip(" " + TAB)
        original = line.lstrip(" " + TAB)
        if "test-tree-walk" in original and (code.startswith("import ") or code.startswith("export ")):
            imports.append({"file": rel, "line": original.rstrip(NL)})
        offset += len(line)
import_files = sorted({item["file"] for item in imports})
if import_files != sorted([home_rel, onboarding_rel]):
    fail("test-tree-walk import census mismatch: " + json.dumps(imports))
print(json.dumps({"tipTestTreeWalkImports": imports}, sort_keys=True))

code_commit = "9510b9506ca2e92b1a5686cbd1c684c8203b245d"
changed = subprocess.check_output(["git", "-C", REPO, "show", "--name-only", "--format=", code_commit], text=True).split(NL)
changed = sorted(line for line in changed if line)
expected_changed = sorted([helper_rel, home_rel, onboarding_rel])
if changed != expected_changed:
    fail("code commit scope mismatch: " + json.dumps(changed))
print(json.dumps({"codeCommitChangedFiles": changed}))


def reconstruct_test(parsed_text, tip_text, anchor):
    spans = sorted([item for item in declarations(parsed_text) if item["name"] in TARGETS], key=lambda item: item["start"])
    if len(spans) != 2:
        fail("reconstruction could not find pair")
    first, last = spans
    if parsed_text[last["end"]:last["end"] + 2] != NL + NL:
        fail("pair is not followed by the declared blank line")
    expected = parsed_text[:first["start"]] + parsed_text[last["end"] + 2:]
    old_react = 'import { isValidElement as isElement, type ReactElement, type ReactNode } from "react";'
    new_react = 'import { type ReactElement } from "react";'
    if expected.count(old_react) != 1:
        fail("React import anchor count mismatch")
    expected = expected.replace(old_react, new_react, 1)
    addition = "// FIX-TEST-TREEWALK-DEDUPE-001: shared tree-walk helpers (test-only module)." + NL + 'import { childNodes, collectButtons } from "./test-tree-walk";'
    if expected.count(anchor) != 1:
        fail("import anchor count mismatch")
    expected = expected.replace(anchor, anchor + NL + addition, 1)
    if expected != tip_text:
        at = 0
        while at < len(expected) and at < len(tip_text) and expected[at] == tip_text[at]:
            at += 1
        fail("reconstructed test bytes differ from tip at offset " + str(at))
    return sha(expected)


home_tip = read(TIP, home_rel)
onboarding_tip = read(TIP, onboarding_rel)
reconstructed_home = reconstruct_test(home_text, home_tip, 'import { pathNodeFixture } from "./path-node-fixture";')
reconstructed_onboarding = reconstruct_test(onboarding_text, onboarding_tip, 'import type { InstalledPack } from "./language";')
print(json.dumps({"reconstructedTestSha256": {"home": reconstructed_home, "onboarding": reconstructed_onboarding}, "assertionAndBodyBytesUnchanged": True}, sort_keys=True))
print("REVIEW_PROOF_PASS")
