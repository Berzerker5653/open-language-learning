#!/usr/bin/env python3
"""Generate ux-live-walk.py step files from the serve-walk copy dumps.

Reads the button/input rects the CDP walk recorded at the SAME viewport size
and emits real click coordinates (rect centers) for the live Tauri window.

usage: ux-live-steps.py <tag> <evidence-dir> <out-steps.json>
"""
import json
import sys

tag, evdir, out = sys.argv[1], sys.argv[2], sys.argv[3]


def dump(name):
    return json.load(open(f"{evdir}/copy-{tag}-{name}.json"))


def center(el):
    x, y, w, h = el["rect"]
    return f"{x + w // 2},{y + h // 2}"


def find_btn(d, text, nth=0, disabled=None):
    hits = [b for b in d["buttons"] if text.lower() in (b["text"] or "").lower()]
    if disabled is not None:
        hits = [b for b in hits if b["disabled"] == disabled]
    return hits[nth]


steps = []


def add(label, act, arg=None, **extra):
    steps.append({"label": label, "act": act, "arg": arg, **extra})


d01 = dump("01b-name-whitespace")
name_inp = next(i for i in d01["inputs"] if i["id"] == "profile-name")
create = find_btn(d01, "Create local profile")

dpack = dump("03-packs")
cont_dis = find_btn(dpack, "Continue", disabled=True)
radios = [i for i in dpack["inputs"] if (i.get("type") or "").lower() == "radio"]
ru = next(i for i in radios if "russian" in (i.get("label") or "").lower())
installs = [b for b in dpack["buttons"] if (b["text"] or "").strip() == "Install"]

dinst = dump("04-installed")
cont_en = find_btn(dinst, "Continue", disabled=False)

dmic = dump("05-mic")
skip = find_btn(dmic, "Skip for now")

dhome = dump("06-home")
nav = {}
for t in ("Today", "My Words", "Progress", "Settings"):
    nav[t] = find_btn(dhome, t)
start = find_btn(dhome, "Start")

# order matters: after nav sweep v1 dumped screens in numeric order; mywords
# screen from the sweep loop is 12-mywords, add-form 15-add-form-open
dmw = dump("12-mywords")
addtog = find_btn(dmw, "Add a word")

dform = dump("15-add-form-open")
addbtn = find_btn(dform, "Add to my words")
surface = next(i for i in dform["inputs"] if i["id"] == "mine-surface")

junk = ";lkj ".join("asdf qwer zxcv !@#$ 0987" for _ in range(8))

add("welcome", "shot")
add("click-name-field", "click", center(name_inp))
add("type-whitespace", "type", "     ", expect_change=False)
add("name-whitespace", "shot")
add("type-junk-name", "type", junk)
add("name-junk", "shot")
add("clear-name", "key", "ctrl+a")
add("delete-name", "key", "Delete")
add("type-alex", "type", "Alex")
add("name-alex", "shot")
add("poke-disabled-create", "click", center(create), expect_change=False)
add("create-poked", "shot")
add("create-profile", "click", center(create))
add("wait-packs", "waitchange", 20)
add("packs", "shot")
add("poke-disabled-continue", "click", center(cont_dis), expect_change=False)
add("continue-poked", "shot")
add("pick-ru", "click", center(ru))
add("ru-selected", "shot")
add("install-ru", "click", center(installs[1]))
add("wait-install", "waitchange", 120)
add("installed", "shot")
add("continue-after-install", "click", center(cont_en))
add("wait-mic", "waitchange", 15)
add("mic", "shot")
add("skip-mic", "click", center(skip))
add("wait-home", "waitchange", 15)
add("wait-home-stable", "sleep", 2)
add("home", "shot")
add("goto-mywords", "click", center(nav["My Words"]))
add("mywords", "shot")
add("open-add-form", "click", center(addtog))
add("add-form", "shot")
add("poke-disabled-add", "click", center(addbtn), expect_change=False)
add("add-empty-poked", "shot")
add("click-surface-field", "click", center(surface))
add("type-word", "type", "testword")
add("submit-add", "click", center(addbtn))
add("added-to-list", "shot")
add("goto-progress", "click", center(nav["Progress"]))
add("progress", "shot")
add("goto-settings", "click", center(nav["Settings"]))
add("settings", "shot")
add("scroll-settings", "wheel", 12)
add("settings-scrolled", "shot")
add("goto-today", "click", center(nav["Today"]))
add("back-home", "shot")
add("start-practice", "click", center(start))
add("wait-session", "waitchange", 15)
add("session-open", "shot")

json.dump(steps, open(out, "w"), indent=1)
print(f"{len(steps)} steps -> {out}")
