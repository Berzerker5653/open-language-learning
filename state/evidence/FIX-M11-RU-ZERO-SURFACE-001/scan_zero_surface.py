#!/usr/bin/env python3
# Zero-surface defect-string scanner (FIX-M11-RU-ZERO-SURFACE-001).
# Counts occurrences of the two M11 RU defect byte strings (NFC+NFD, raw + JSON-escaped
# representations, parsed JSONL string values, raw bytes of wav files) under a pack root.
import argparse, json, os, unicodedata, datetime

DEFECTS = {
    "M11-D-021": "\u0430\u0301\u043a\u043a\u0443\u0440\u0430\u0442\u043d\u043e",
    "M11-D-022": "\u0432\u044b\u0445\u043e\u0301\u0434\u043d\u044b\u0435",
}
TEXT_EXT = {".jsonl", ".json", ".yaml", ".yml", ".md", ".txt", ".csv", ".toml"}

def forms_of(s):
    nfc, nfd = unicodedata.normalize("NFC", s), unicodedata.normalize("NFD", s)
    return sorted(set([nfc, nfd]))

def esc_forms_of(s):
    return [json.dumps(f, ensure_ascii=True)[1:-1] for f in forms_of(s)]

def walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from walk_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_strings(v)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="pack-root")
    args = ap.parse_args()

    per_file = {}
    scanned = 0
    for root, _, files in os.walk(args.root):
        for fn in files:
            fp = os.path.join(root, fn)
            ext = os.path.splitext(fn)[1].lower()
            if ext == ".jsonl":
                data, parsed_blobs = "", []
                with open(fp, encoding="utf-8") as fh:
                    for line in fh:
                        data += line
                        try:
                            parsed_blobs.append(json.dumps(json.loads(line), ensure_ascii=False))
                        except Exception:
                            pass
                text = data + "\n" + "\n".join(parsed_blobs)
            elif ext in TEXT_EXT:
                text = open(fp, encoding="utf-8", errors="replace").read()
            elif ext == ".wav":
                text = open(fp, "rb").read().decode("latin-1")
            else:
                continue
            scanned += 1
            rel = os.path.relpath(fp, args.root)
            for name, s in DEFECTS.items():
                cnt = sum(text.count(f) for f in forms_of(s)) + sum(text.count(e) for e in esc_forms_of(s))
                if cnt:
                    e = per_file.setdefault(rel, {})
                    e[name] = e.get(name, 0) + cnt
    totals = {n: sum(v.get(n, 0) for v in per_file.values()) for n in DEFECTS}
    out = {
        "method": ("zero-surface count: NFC+NFD forms + JSON-ensure_ascii escape forms; "
                   "raw file text + parsed-JSONL re-serialized strings + raw wav bytes (latin-1)"),
        "measured_at": datetime.date.today().isoformat(),
        "label": args.label,
        "root": args.root,
        "files_scanned": scanned,
        "totals": totals,
        "per_file": per_file,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"label": args.label, "files_scanned": scanned, "totals": totals,
                      "per_file": per_file}, ensure_ascii=False))

if __name__ == "__main__":
    main()
