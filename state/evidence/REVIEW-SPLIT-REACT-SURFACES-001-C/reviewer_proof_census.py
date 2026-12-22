#!/usr/bin/env python3
"""REVIEW-SPLIT-REACT-SURFACES-001-C — reviewer AXIS A measurement probe.

Different algorithm family from the lane (which used mechanical line-carve
scripts + boundary asserts + full vitest). This probe parses the actual
TypeScript/JSX ASTs with the TypeScript compiler API (Node.js + apps/desktop's
typescript package):
  P1  useState census per file: every useState call's destructured state name,
      for App.tsx and each slice module, at the reviewed commit.
  P2  moved-name census: for every state name the lane CLAIMS moved, the probe
      asserts zero useState declarations remain in App.tsx and the name's
      useState exists in the claimed owning module.
  P3  Deps interface field counts (top-level members only, per the contract's
      counting convention) for the named *Deps/*SliceDeps interfaces.
  P4  import-graph: no file in the tree imports a deleted module.
  P5  handler/hook export census: the slice modules' exported hook names.
Exit 0 = all PASS; any FAIL prints the measured detail.
"""
import json, subprocess, sys

WT = "/home/hunter/.hermes/cache/scratch/review-split-react-c/wt"
jsf = f"{WT}/apps/desktop/_review_probe.cjs"
SRC = sys.argv[1] if len(sys.argv) > 1 else f"{WT}/apps/desktop/src"
JS = r"""
const TS6 = "/home/hunter/game-dev/LTS/node_modules/.pnpm/typescript@6.0.3/node_modules/typescript/lib/typescript.js";
const ts = (() => { try { const t = require("typescript"); if (t.ScriptTarget) return t; } catch {} return require(TS6); })();
const fs = require("fs");
const path = require("path");

const SRC = process.argv[2];
const OUT = {};

function walk(node, cb) { cb(node); ts.forEachChild(node, n => walk(n, cb)); }

function stateNames(file) {
  const sf = ts.createSourceFile(file, fs.readFileSync(file, "utf8"), ts.ScriptTarget.ESNext, true);
  const names = [];
  walk(sf, n => {
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === "useState") {
      const st = n.parent;
      if (ts.isVariableDeclaration(st) && ts.isArrayBindingPattern(st.name)) {
        const e0 = st.name.elements[0];
        if (ts.isBindingElement(e0) && ts.isIdentifier(e0.name)) names.push(e0.name.text);
      } else if (ts.isVariableDeclaration(st) && ts.isIdentifier(st.name)) {
        names.push(st.name.text);
      }
    }
  });
  return names;
}

function interfaceFields(file) {
  const sf = ts.createSourceFile(file, fs.readFileSync(file, "utf8"), ts.ScriptTarget.ESNext, true);
  const out = {};
  walk(sf, n => {
    if (ts.isInterfaceDeclaration(n)) {
      const ext = (n.heritageClauses || []).map(h => h.types.map(t => t.expression.getText(sf).split(/[<.]/)[0]).join("+"));
      out[n.name.text] = { fields: n.members.length, heritage: ext };
    }
  });
  return out;
}

function importersOf(root, pat) {
  // every .ts/.tsx file (excluding node_modules) whose import specifiers match pat
  const hits = [];
  function allFiles(dir) {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
      if (e.name === "node_modules") continue;
      const p = path.join(dir, e.name);
      if (e.isDirectory()) allFiles(p);
      else if (/\.(ts|tsx)$/.test(e.name)) {
        const txt = fs.readFileSync(p, "utf8");
        const re = new RegExp(pat, "g");
        const m = txt.match(re);
        if (m && m.length) hits.push([path.relative(root, p), m.length]);
      }
    }
  }
  allFiles(root);
  return hits;
}

function exportedNames(file) {
  const sf = ts.createSourceFile(file, fs.readFileSync(file, "utf8"), ts.ScriptTarget.ESNext, true);
  const names = [];
  walk(sf, n => {
    if (n.modifiers && n.modifiers.some(m => m.kind === ts.SyntaxKind.ExportKeyword)) {
      if ((ts.isFunctionDeclaration(n) || ts.isClassDeclaration(n) || ts.isInterfaceDeclaration(n)) && n.name) names.push(n.name.text);
      if (ts.isVariableStatement(n)) n.declarationList.declarations.forEach(d => ts.isIdentifier(d.name) && names.push(d.name.text));
    }
  });
  return names;
}

// P1: useState census per file
const files = {
  app: "App.tsx",
  freeWriting: "app/free-writing-slice.ts",
  capture: "app/capture-wiring.ts",
  onboarding: "app/onboarding-slice.ts",
  settings: "app/settings-slice.ts",
};
OUT.useState = {};
for (const [k, rel] of Object.entries(files)) {
  const p = path.join(SRC, rel);
  OUT.useState[k] = { path: rel, exists: fs.existsSync(p), states: fs.existsSync(p) ? stateNames(p) : [] };
}

// P3: interface field counts over all files that declare the named interfaces
const targets = ["CaptureWiringDeps","OnboardingSliceDeps","OnboardingWiringDeps","SettingsSliceDeps","SettingsAudioWiringDeps","FreeWritingSliceDeps","SettingsWiringDeps","SettingsPrimeDeps"];
OUT.interfaces = {};
function scanIfaces(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (e.name !== "node_modules") scanIfaces(p); }
    else if (/\.(ts|tsx)$/.test(e.name)) {
      const ifs = interfaceFields(p);
      for (const t of targets) if (ifs[t]) OUT.interfaces[t] = { file: path.relative(SRC, p), ...ifs[t] };
    }
  }
}
scanIfaces(SRC);

// P4: importers of deleted modules
OUT.deletedImporters = {
  onboardingWiring: importersOf(SRC, "from\\s+\"\\.[^\"]*onboarding-wiring\"|require\\([^)]*onboarding-wiring"),
  settingsAudioWiring: importersOf(SRC, "from\\s+\"\\.[^\"]*settings-audio-wiring\"|require\\([^)]*settings-audio-wiring"),
};
// also any textual mention of the deleted module names anywhere under src
OUT.deletedMentions = {
  onboardingWiring: importersOf(SRC, "onboarding-wiring"),
  settingsAudioWiring: importersOf(SRC, "settings-audio-wiring"),
};

// P5: exported hook/function names of the slice modules
OUT.exports = {};
for (const [k, rel] of Object.entries(files)) {
  if (k === "app") continue;
  const p = path.join(SRC, rel);
  OUT.exports[k] = fs.existsSync(p) ? exportedNames(p) : "MISSING";
}

console.log(JSON.stringify(OUT, null, 1));
"""
# NOTE (verification-contract pitfall): bare require() resolves from the
# SCRIPT's directory, not cwd — write the JS INSIDE the worktree (which has
# the node_modules symlink) or `require("typescript")` cannot resolve.
open(jsf, "w").write(JS)
r = subprocess.run(["node", jsf, SRC], capture_output=True, text=True)
if r.returncode != 0:
    print("NODE FAIL", r.stderr[:2000]); sys.exit(2)
data = json.loads(r.stdout)

fails = []
def chk(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  {detail}" if detail else ""))
    if not ok: fails.append(name)

st = data["useState"]
fw = ["fwPrompt","fwPromptError","fwOffset","fwText","fwResult","fwSubmitting","fwJournal","fwCheckError","fwJournalError","fwMeters"]
cap = ["recording","attemptUrl","clipPlaying"]
sets = ["budget","micDevice","micDevices","playbackDevice","playbackOutputs","canRouteOutput","romajiMode","kanaKeyboard","explainSettings","settingsExportPath","settingsError","settingsLoading"]

app_states = set(st["app"]["states"])
for group, owner, key in [("fw*", "useFreeWritingSlice","freeWriting"), ("capture", "capture-wiring","capture"), ("settings/audio","useSettingsSlice","settings")]:
    for nm in {"fw*":fw,"capture":cap,"settings/audio":sets}[group]:
        in_app = nm in app_states
        in_owner = nm in set(st[key]["states"])
        chk(f"{nm}: useState OUT of App.tsx and IN {owner}", (not in_app) and in_owner,
            f"app={in_app} owner={in_owner}")

# onboarding: lane claims 10 speech/mic/profileName useStates owned by onboarding-slice
ob = st["onboarding"]["states"]
chk("onboarding-slice.ts exists and owns >=10 useStates", st["onboarding"]["exists"] and len(ob) >= 10, f"count={len(ob)} names={ob}")

# totals
chk("App.tsx useState count == 137 (record claims exactly 137)", len(app_states if False else st["app"]["states"]) == 137, f"measured={len(st['app']['states'])}")
chk("free-writing-slice owns exactly the 10 fw states", set(st["freeWriting"]["states"]) == set(fw), f"{st['freeWriting']['states']}")
chk("capture-wiring owns exactly the 3 capture states", set(st["capture"]["states"]) == set(cap), f"{st['capture']['states']}")
chk("settings-slice owns exactly the 12 settings states", set(st["settings"]["states"]) == set(sets), f"{st['settings']['states']}")

# P3 claimed counts at d00f3967
ifs = data["interfaces"]
chk("CaptureWiringDeps == 29 top-level fields", ifs.get("CaptureWiringDeps",{}).get("fields") == 29, f"{ifs.get('CaptureWiringDeps')}")
chk("OnboardingSliceDeps == 26 top-level fields", ifs.get("OnboardingSliceDeps",{}).get("fields") == 26, f"{ifs.get('OnboardingSliceDeps')}")
chk("SettingsSliceDeps == 10 top-level fields", ifs.get("SettingsSliceDeps",{}).get("fields") == 10, f"{ifs.get('SettingsSliceDeps')}")
chk("OnboardingWiringDeps absent (module deleted)", "OnboardingWiringDeps" not in ifs, f"{ifs.get('OnboardingWiringDeps')}")
chk("SettingsAudioWiringDeps absent (module deleted)", "SettingsAudioWiringDeps" not in ifs, f"{ifs.get('SettingsAudioWiringDeps')}")

# P4
chk("zero importers of ./onboarding-wiring", data["deletedImporters"]["onboardingWiring"] == [], f"{data['deletedImporters']['onboardingWiring']}")
chk("zero importers of ./settings-audio-wiring", data["deletedImporters"]["settingsAudioWiring"] == [], f"{data['deletedImporters']['settingsAudioWiring']}")
chk("zero textual mentions of 'onboarding-wiring' anywhere under src", data["deletedMentions"]["onboardingWiring"] == [], f"{data['deletedMentions']['onboardingWiring']}")
chk("zero textual mentions of 'settings-audio-wiring' anywhere under src", data["deletedMentions"]["settingsAudioWiring"] == [], f"{data['deletedMentions']['settingsAudioWiring']}")

print(json.dumps({"app_state_count": len(st["app"]["states"]),
                  "counts": {k: len(v["states"]) for k,v in st.items()},
                  "interfaces": ifs}, indent=1))
print("PROBE_RESULT:", "FAIL" if fails else "PASS", f"({len(fails)} fails)")
sys.exit(1 if fails else 0)
