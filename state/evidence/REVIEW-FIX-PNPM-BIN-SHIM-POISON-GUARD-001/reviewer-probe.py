#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile
from pathlib import Path

NL = chr(10)
DQ = chr(34)
SQ = chr(39)


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def target(root, rel):
    path = root / "node_modules" / rel
    put(path, "#!/usr/bin/env node" + NL)
    return path


def shim(path, body):
    put(path, body)


def run_guard(guard, root):
    return subprocess.run(
        [sys.executable, str(guard), "--root", str(root)],
        capture_output=True,
        text=True,
    )


def healthy_body(rel):
    return (
        "#!/bin/sh" + NL
        + "exec node " + DQ + "$basedir_abs" + DQ + "/" + SQ + rel + SQ + " \"$@\"" + NL
        + "# cmd-shim-target=" + rel + NL
    )


def concat_body(rel):
    return (
        "#!/bin/sh" + NL
        + "exec node " + DQ + "$basedir_abs" + DQ + "/" + rel + " \"$@\"" + NL
        + "# cmd-shim-target=" + rel + NL
    )


def absolute_body(path):
    return "#!/bin/sh" + NL + "exec node " + str(path) + " \"$@\"" + NL


def check_case(guard, name, setup, expected_rc, expected_text):
    with tempfile.TemporaryDirectory(prefix="reviewer-shim-root-") as root_s:
        with tempfile.TemporaryDirectory(prefix="reviewer-shim-outside-") as outside_s:
            root = Path(root_s)
            outside = Path(outside_s)
            setup(root, outside)
            result = run_guard(guard, root)
            output = result.stdout + result.stderr
            ok = result.returncode == expected_rc and expected_text in output
            print(name + ": rc=" + str(result.returncode) + " expected=" + str(expected_rc) + " match=" + str(expected_text in output) + " PASS=" + str(ok))
            if not ok:
                print(output)
            if not ok:
                raise SystemExit(1)


def main():
    guard = Path(sys.argv[1]).resolve()
    rel = "../pkg/bin/tool.js"

    def healthy(root, outside):
        target(root, "pkg/bin/tool.js")
        shim(root / "node_modules/.bin/quoted", healthy_body(rel))
        shim(root / "node_modules/.bin/concat", concat_body(rel))
        os.symlink("../pkg/bin/tool.js", root / "node_modules/.bin/link")

    check_case(guard, "healthy shapes", healthy, 0, "problems: 0")

    def bare_absolute_missing(root, outside):
        bad = outside / "wt/node_modules/x/bin/vitest.mjs"
        shim(root / "node_modules/.bin/bare-absolute", absolute_body(bad))

    check_case(guard, "bare absolute missing", bare_absolute_missing, 1, "bare-absolute")

    def bare_absolute_existing(root, outside):
        bad = target(outside, "x/bin/vitest.mjs")
        shim(root / "node_modules/.bin/bare-existing", absolute_body(bad))

    check_case(guard, "bare absolute existing outside", bare_absolute_existing, 1, "OUTSIDE root")

    def multiple(root, outside):
        shim(root / "node_modules/.bin/first-missing", healthy_body("../pkg/bin/missing.js"))
        bad = outside / "wt/node_modules/x/bin/other.js"
        shim(root / "node_modules/.bin/second-poison", absolute_body(bad))

    def multiple_assert(root, outside):
        multiple(root, outside)
        result = run_guard(guard, root)
        output = result.stdout + result.stderr
        ok = result.returncode == 1 and "first-missing" in output and "second-poison" in output
        print("multiple offenders named: rc=" + str(result.returncode) + " PASS=" + str(ok))
        if not ok:
            print(output)
            raise SystemExit(1)

    with tempfile.TemporaryDirectory(prefix="reviewer-shim-root-") as root_s:
        with tempfile.TemporaryDirectory(prefix="reviewer-shim-outside-") as outside_s:
            multiple_assert(Path(root_s), Path(outside_s))

    def unreadable(root, outside):
        path = root / "node_modules/.bin/unreadable"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(bytes([255]))

    check_case(guard, "unreadable entry", unreadable, 1, "unreadable entry")

    def symlinked_bin(root, outside):
        real = root / "node_modules/real-bin"
        real.mkdir(parents=True)
        os.symlink("real-bin", root / "node_modules/.bin")

    check_case(guard, "symlinked .bin", symlinked_bin, 1, ".bin is a symlink")

    def subdirectory(root, outside):
        (root / "node_modules/.bin/nested").mkdir(parents=True)

    check_case(guard, "subdirectory under .bin", subdirectory, 1, "subdirectory")

    def targetless(root, outside):
        shim(root / "node_modules/.bin/no-target", "#!/bin/sh" + NL + "exec something-else \"$@\"" + NL)

    check_case(guard, "targetless entry", targetless, 1, "no invokable target")
    print("REVIEWER PROBE PASS")


if __name__ == "__main__":
    main()
