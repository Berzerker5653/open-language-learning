#!/usr/bin/env python3
"""OCR-find a phrase in a screenshot and print the click center.

usage: ux_ocr.py <png> "<phrase>" [more phrases...]
Prints one JSON line per phrase: {"phrase":..., "x":..., "y":..., "words":...}
OCR is a locator hint only — every click is confirmed by a state change.
"""
import json
import subprocess
import sys

png, phrases = sys.argv[1], sys.argv[2:]
r = subprocess.run(
    ["tesseract", png, "-", "tsv"], capture_output=True, text=True
)
rows = []
for line in r.stdout.splitlines()[1:]:
    c = line.split("\t")
    if len(c) < 12 or c[11] in ("", "-1"):
        continue
    try:
        conf = float(c[10])
    except ValueError:
        continue
    if conf < 35:
        continue
    rows.append({
        "text": c[11], "left": int(c[6]), "top": int(c[7]),
        "w": int(c[8]), "h": int(c[9]), "conf": conf,
    })

for phrase in phrases:
    tokens = phrase.split()
    hit = None
    if len(tokens) == 1:
        for r_ in rows:
            if r_["text"].lower().startswith(tokens[0].lower()):
                hit = r_
                break
    else:
        for i in range(len(rows) - len(tokens) + 1):
            window = rows[i : i + len(tokens)]
            # same line: vertical overlap, horizontal order, small gaps
            same_line = all(abs(w["top"] - window[0]["top"]) < max(w["h"], window[0]["h"]) for w in window)
            in_order = all(window[j]["left"] < window[j + 1]["left"] for j in range(len(window) - 1))
            adjacent = all(window[j + 1]["left"] - (window[j]["left"] + window[j]["w"]) < 60 for j in range(len(window) - 1))
            if same_line and in_order and adjacent and all(
                w["text"].lower().startswith(t.lower()) for w, t in zip(window, tokens)
            ):
                hit = {
                    "left": window[0]["left"],
                    "top": min(w["top"] for w in window),
                    "w": window[-1]["left"] + window[-1]["w"] - window[0]["left"],
                    "h": max(w["h"] for w in window),
                    "words": " ".join(w["text"] for w in window),
                }
                break
    if hit is None:
        print(json.dumps({"phrase": phrase, "found": False}))
    else:
        print(json.dumps({
            "phrase": phrase, "found": True,
            "x": hit["left"] + hit["w"] // 2, "y": hit["top"] + hit["h"] // 2,
            "box": [hit["left"], hit["top"], hit["w"], hit["h"]],
            "words": hit.get("words", phrase),
        }))
