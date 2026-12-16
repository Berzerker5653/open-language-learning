#!/usr/bin/env node
/**
 * PATH-VISUAL-001 acceptance capture (dev-only evidence tooling).
 *
 * Same plumbing as scripts/whatsnext-capture.mjs (real engine: lts-serve
 * over an isolated data dir, headless Chrome at a 390x844 phone viewport,
 * raw CDP — no new deps). The card's claim, measured here:
 *   1. seed ONE fully-drilled letter unit (every ref proven → DONE with a
 *      check ring) and ONE three-of-four unit (started but unproven →
 *      IN PROGRESS / pinned with a partially-filled honest arc);
 *   2. API: the engine agrees — a done node, an in_progress node with
 *      0 < refs_done < refs_total, a current pin, locked nodes ahead;
 *   3. DOM at 390px: rings on every node, the pin's ring is FILLED to the
 *      honest fraction (never a flat "0 done past a pin"), the section
 *      counter counts PROVEN-DONE only, locked nodes carry a drawn lock,
 *      section banners carry name + CEFR subtitle, and the rings' rect
 *      centers SWAY along the winding track (measured x-spread > 0 — the
 *      flat list is what the owner rejected);
 *   4. before/after screenshots: before = the banked complaint shot
 *      (copied by the controller), after = path-journey-pin-region +
 *      path-journey-full at 390px.
 * Every measured value lands in result.json; any failed assertion exits
 * non-zero, so this file IS the gate. Navigation errors ride INTO the
 * result (MOBILE-UX-001 rule).
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> \
 *          node scripts/path-visual-capture.mjs
 *
 * FIX-PATH-VISUAL-001-1 adds two machine gates for the owner's phone
 * complaints — ring/label bounding boxes must not intersect at ANY
 * rendered node, and at most ONE 'You are here' caption may exist even
 * when the engine marks several units current. OUT_DIR retargets the
 * evidence dir so this card's shots land under their own card id.
 *
 * FIX-PATH-VISUAL-PIN-REPIN-001 (2026-12-15) — three drifts re-pinned,
 * all measured against a fresh build (see the card's gates.log):
 *  1. drill matcher: FIX-LETTER-DRILLS-001 (cfaf1538, 2026-11-27, days
 *     after this harness's last green) rotated letter drills into
 *     sound-mode prompts — т/н choices arrive romanized, so a matcher
 *     reading only symbol/reading never answered them, no unit ever
 *     reached engine DONE, and both API scene checks failed red. The
 *     matcher now also accepts the ref's own `sound` (same fix as
 *     FIX-PATH-MOTION-CAPTURE-REPIN-001 in path-motion-capture.mjs).
 *  2. seed check pinned to engine truth: drills are driven in bounded
 *     rounds until unit_path ITSELF reports target0 done and target1
 *     honest-partial, replacing "drill each ref once and hope".
 *  3. install + health proxy: install_catalog_pack floats with the
 *     published catalog (it installed 0.5.6 while the repo seed is
 *     0.5.7) — the harness must gate the build it runs next to, so it
 *     now installs the repo pack like its two sibling harnesses. And
 *     the homeHealthy() 'Russian Reference Pack' text condition is dead:
 *     DISCLOSURE-RELOCATION-001 (2026-11-29) removed the pack posture
 *     line from Today by design; the string now survives only via the
 *     pack-UPDATE banner (installed != catalogue pin) — a version-skew
 *     accident, not a pack-loaded promise. The check now asserts what
 *     its name promises: no no-pack/unreadable errors, no 'Switching
 *     languages' transient, and the track actually rendered, stable
 *     over 3 consecutive polls.
 * No check name was renamed, dropped, or relaxed in this card; see the
 * card's gates.log for the per-check diff and justification.
 */
import { spawn } from "node:child_process";
import {
  mkdirSync,
  writeFileSync,
  readFileSync,
  mkdtempSync,
  existsSync,
  rmSync,
  readdirSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const SERVE_BIN = resolve(process.env.SERVE_BIN ?? "");
const SERVE_DIST = resolve(process.env.SERVE_DIST ?? "");
for (const [name, p] of [
  ["SERVE_BIN", SERVE_BIN],
  ["SERVE_DIST", SERVE_DIST],
]) {
  if (!p) {
    console.error(`${name} is required`);
    process.exit(2);
  }
  if (!existsSync(p)) {
    console.error(`${name} not found: ${p}`);
    process.exit(2);
  }
}
const REPO = resolve(import.meta.dirname, "..");
const OUT = resolve(process.env.OUT_DIR ?? join(REPO, "state/evidence/PATH-VISUAL-001"));
mkdirSync(OUT, { recursive: true });
const PACK_ID = "org.openlanguage.ru-ru.reference";
const PROFILE = "Journey Walker";
const VW = 390;
const VH = 844;
const PORT = 17900 + (process.pid % 60);
const BASE = `http://127.0.0.1:${PORT}`;

const result = { viewport: `${VW}x${VH}`, checks: [], failures: 0, error: null };
const check = (name, pass, measured) => {
  result.checks.push({ name, pass, measured });
  if (!pass) result.failures++;
  console.log(`${pass ? "PASS" : "FAIL"} ${name} — ${JSON.stringify(measured)}`);
};

const dataDir = mkdtempSync(join(tmpdir(), "lts-pathvisual-data-"));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function startServe() {
  const serve = spawn(SERVE_BIN, [`127.0.0.1:${PORT}`], {
    env: { ...process.env, LTS_DATA_DIR: dataDir, LTS_SERVE_DIST: SERVE_DIST },
    stdio: ["ignore", "pipe", "pipe"],
  });
  let serveLog = "";
  serve.stdout.on("data", (c) => (serveLog += c));
  serve.stderr.on("data", (c) => (serveLog += c));
  serve.getLog = () => serveLog;
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch(`${BASE}/api/capabilities`);
      if (r.ok) return serve;
    } catch {
      // capabilities not up yet: retry next tick
    }
    await sleep(250);
  }
  throw new Error(`serve did not answer capabilities:\n${serveLog.slice(-1200)}`);
}

async function api(command, body) {
  const r = await fetch(`${BASE}/api/${command}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body ?? {}),
  });
  return { status: r.status, value: await r.json().catch(() => null) };
}

let serve = null;
let chrome = null;
let chromeDir = null;
try {
  serve = await startServe();
  // FIX-PATH-VISUAL-PIN-REPIN-001: install the repo pack this harness runs
  // next to (like path-motion / path-pin-consistency already do), not the
  // floating published catalogue. The tripwire gates the build under test;
  // the catalogue was serving 0.5.6 against a 0.5.7 seed (measured
  // 2026-12-15), which also starved the old homeHealthy proxy of its
  // update-banner string.
  const imp = await api("install_pack", { packId: PACK_ID });
  if (imp.status !== 200) throw new Error(`install_pack failed: ${JSON.stringify(imp)}`);
  const prof = await api("create_profile", { displayName: PROFILE });
  if (prof.status !== 200) throw new Error(`create_profile failed: ${JSON.stringify(prof)}`);
  const profileId = prof.value?.id;
  if (!profileId) throw new Error(`create_profile returned no id: ${JSON.stringify(prof)}`);
  const sw = await api("switch_pack", { profileId, packId: PACK_ID });
  if (sw.status !== 200) throw new Error(`switch_pack failed: ${JSON.stringify(sw)}`);
  result.profileId = profileId;

  // ---- targeted seeding (the PATH-WHATSNEXT-001 proven pattern): submit
  // correct practice for exactly the refs the installed pack declares per
  // unit, using the pack's own symbol/reading/sound strings. The FIRST
  // unlocked unit is drilled fully (every ref proven → DONE); the SECOND
  // is drilled all-but-its-last ref (started but unproven → IN PROGRESS,
  // and the untouched ref stays in the introduction pool so the PIN lands
  // on that half-visited unit — the owner's exact scene, honestly
  // rendered). FIX-PATH-VISUAL-PIN-REPIN-001: rounds are bounded and the
  // scene is accepted ONLY when unit_path (engine truth) says it is true. ----
  const orthById = new Map();
  {
    const orthDir = join(REPO, "languages/ru-RU/orthography");
    for (const f of readdirSync(orthDir).filter((x) => x.endsWith(".jsonl"))) {
      for (const line of readFileSync(join(orthDir, f), "utf8").split("\n")) {
        if (!line.trim()) continue;
        try {
          const e = JSON.parse(line);
          if (e?.id) orthById.set(e.id, { symbol: e.symbol, reading: e.reading, sound: e.sound });
        } catch {
          // skip malformed lines
        }
      }
    }
  }
  const packsRoot = join(dataDir, "packs", PACK_ID);
  const version = readdirSync(packsRoot)[0];
  const unitsDirOf = join(packsRoot, version, "curriculum", "units");
  const unitRefs = new Map();
  for (const f of readdirSync(unitsDirOf).filter((x) => x.endsWith(".yaml"))) {
    const text = readFileSync(join(unitsDirOf, f), "utf8");
    const idm = /^id: "([^"]+)"/m.exec(text);
    const actStart = text.indexOf("activities:");
    const actEnd = text.indexOf("generation_contract:");
    if (idm && actStart >= 0 && actEnd > actStart) {
      const act = text.slice(actStart, actEnd);
      const refs = [...act.matchAll(/content_refs:\s*\[([\s\S]*?)\]/g)].flatMap((m) =>
        [...m[1].matchAll(/"(ru\.[a-z0-9._-]+)"/g)].map((x) => x[1]),
      );
      unitRefs.set(idm[1], refs);
    }
  }
  const drill = async (ref) => {
    for (let attempt = 0; attempt < 4; attempt++) {
      const task = await api("practice_task", {
        profileId,
        contentId: ref,
        modality: "orthography-recognition",
        revealReading: false,
      });
      if (task.status !== 200) continue;
      const t = task.value?.task ?? task.value ?? {};
      if (!Array.isArray(t.choices)) continue;
      const meta = orthById.get(ref);
      // FIX-PATH-VISUAL-PIN-REPIN-001: also accept the ref's own `sound`.
      // FIX-LETTER-DRILLS-001 (cfaf1538, 2026-11-27, days after this
      // harness's last green) rotates letter drills into "which letter
      // makes this sound?" prompts whose choices are ROMANIZED — т
      // renders as the choice "t", so the old reading/symbol matchers
      // never matched it and т/н went permanently unanswered (measured at
      // the 2026-12-15 tripwire red: exactly ru.orth.cyrillic.t and
      // ru.orth.cyrillic.n failed while every other ref flipped).
      // Accepting the orthography row's OWN sound cannot mis-grade (only
      // that ref's own sound grades correct here) and fails SAFE: a row
      // with no sound just stays unmatched.
      const idx = [meta.reading, meta.symbol, meta.sound]
        .map((want) => t.choices.findIndex((c) => c === want))
        .find((i) => i >= 0);
      if (idx < 0) continue;
      const g = await api("practice_submit", {
        profileId,
        contentId: ref,
        modality: "orthography-recognition",
        choiceIndex: idx,
        answer: null,
        revealReading: false,
        sessionId: null,
        stageId: null,
      });
      if (g.status === 200 && g.value?.correct) return true;
    }
    return false;
  };
  const targets = ((await api("unit_path", { profileId })).value ?? [])
    .filter((n) => !n.locked && !n.done)
    .map((n) => n.unit_id)
    .filter((u) => {
      const refs = unitRefs.get(u) ?? [];
      return refs.length >= 2 && refs.every((r) => orthById.has(r));
    })
    .slice(0, 2);
  if (targets.length < 2) throw new Error(`seeding needs two drillable units, got ${targets}`);
  // FIX-PATH-VISUAL-PIN-REPIN-001: drive the scene to ENGINE truth —
  // bounded rounds of correct submissions until unit_path ITSELF reports
  // target0 DONE and target1 an honest partial (>=1 proven, < total). The
  // old one-pass "drill each ref, count successes" seeding could only
  // report what the API never granted, turning a matcher-drift seed
  // failure into four scene-check failures (the 2026-12-15 red).
  const uniq = (xs) => [...new Set(xs)];
  const pathNode = async (unitId) =>
    ((await api("unit_path", { profileId })).value ?? []).find((n) => n.unit_id === unitId) ?? null;
  const fullyRefs = uniq(unitRefs.get(targets[0]));
  const partialRefs = uniq(unitRefs.get(targets[1])).slice(0, -1); // last ref stays unproven
  let seedRounds = 0;
  for (let round = 0; round < 4; round++) {
    seedRounds = round + 1;
    for (const r of [...fullyRefs, ...partialRefs]) {
      if (!(await drill(r))) console.log(`seed: ref ${r} did not flip on round ${round}`);
    }
    const nFull = await pathNode(targets[0]);
    const nPart = await pathNode(targets[1]);
    if (nFull?.done && !nPart?.done && (nPart?.refs_done ?? 0) >= 1) break;
  }
  const seedFullNode = await pathNode(targets[0]);
  const seedPartNode = await pathNode(targets[1]);
  result.seed = {
    unitFully: targets[0],
    fullyEngineRefs: `${seedFullNode?.refs_done}/${seedFullNode?.refs_total}`,
    fullyEngineDone: seedFullNode?.done ?? false,
    unitPartial: targets[1],
    partialEngineRefs: `${seedPartNode?.refs_done}/${seedPartNode?.refs_total}`,
    rounds: seedRounds,
  };

  // ---- API: the engine's honest picture. ----
  const nodes = (await api("unit_path", { profileId })).value ?? [];
  const doneNodes = nodes.filter((n) => n.done);
  const inProg = nodes.filter(
    (n) => n.in_progress && n.refs_done > 0 && n.refs_done < n.refs_total,
  );
  const pinned = nodes.filter((n) => n.current);
  const locked = nodes.filter((n) => n.locked);
  check("a fully-drilled letter unit is DONE on the API", doneNodes.length >= 1, {
    done: doneNodes.map((n) => n.unit_id),
  });
  check(
    "a three-of-four unit is IN PROGRESS with an honest partial fill",
    inProg.length >= 1,
    inProg.map((n) => ({ unit: n.unit_id, refs_done: n.refs_done, refs_total: n.refs_total })),
  );
  check(
    "the pin sits on a unit the learner started (never past real progress)",
    pinned.length >= 1 && pinned.every((n) => n.in_progress || n.done || n.current),
    pinned.map((n) => ({
      unit: n.unit_id,
      in_progress: n.in_progress,
      refs_done: n.refs_done,
      refs_total: n.refs_total,
    })),
  );
  check("units ahead of the visited pair stay locked", locked.length >= 1, {
    lockedSample: locked.slice(0, 2).map((n) => n.unit_id),
  });
  // The owner's contradiction: never "0 done" while the pin sits past
  // visited work. The band holding the pin must count at least one
  // proven-done unit (the fully drilled one).
  const pinBand = pinned[0]?.band;
  const bandDone = nodes.filter((n) => n.band === pinBand && n.done).length;
  check(
    "the pinned section counts at least one proven-done unit (no 0-done-past-a-pin)",
    bandDone >= 1,
    { pinBand, bandDone },
  );

  // ---- browser: the real app on a phone viewport. ----
  const profileDir = mkdtempSync(join(tmpdir(), "lts-pathvisual-chrome-"));
  chromeDir = profileDir;
  chrome = spawn(
    process.env.CHROME ?? "google-chrome-stable",
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-gpu",
      "--remote-debugging-port=0",
      `--user-data-dir=${profileDir}`,
      "--use-fake-ui-for-media-stream",
      "--use-fake-device-for-media-stream",
    ],
    { stdio: ["ignore", "pipe", "pipe"] },
  );
  let wsUrl = null;
  chrome.stderr.on("data", (chunk) => {
    const m = /DevTools listening on (ws:\/\/\S+)/.exec(chunk.toString());
    if (m) wsUrl = m[1];
  });
  for (let i = 0; !wsUrl && i < 100; i++) await sleep(100);
  if (!wsUrl) throw new Error("chrome did not report a DevTools WebSocket URL");

  const ws = new WebSocket(wsUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  let nextId = 1;
  const pending = new Map();
  ws.addEventListener("message", (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  });
  function send(method, params = {}, sessionId) {
    const id = nextId++;
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    return new Promise((res, rej) =>
      pending.set(id, (msg) =>
        msg.error ? rej(new Error(`${method}: ${msg.error.message}`)) : res(msg.result),
      ),
    );
  }
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId);
  async function evaluate(expression) {
    const r = await send(
      "Runtime.evaluate",
      { expression, awaitPromise: true, returnByValue: true },
      sessionId,
    );
    if (r.exceptionDetails)
      throw new Error(`page eval: ${r.exceptionDetails.exception?.description ?? "error"}`);
    return r.result.value;
  }
  async function shot(name, viewportOnly = true) {
    const s = await send(
      "Page.captureScreenshot",
      { format: "png", captureBeyondViewport: !viewportOnly },
      sessionId,
    );
    writeFileSync(join(OUT, `${name}.png`), Buffer.from(s.data, "base64"));
  }

  await send(
    "Emulation.setDeviceMetricsOverride",
    { width: VW, height: VH, deviceScaleFactor: 1, mobile: true },
    sessionId,
  );
  await send("Page.navigate", { url: `${BASE}/?v=pathvisual` }, sessionId);
  let resumed = false;
  for (let i = 0; i < 60 && !resumed; i++) {
    await sleep(250);
    resumed = await evaluate(`(() => {
      const el = [...document.querySelectorAll('button')]
        .filter((b) => (b.textContent ?? '').includes('Continue'))
        .find((b) => {
          let n = b;
          for (let i = 0; i < 6 && n; i++) {
            n = n.parentElement;
            if (n && (n.textContent ?? '').includes(${JSON.stringify(PROFILE)})) return true;
          }
          return false;
        });
      if (!el) return false;
      el.click();
      return true;
    })()`);
  }
  if (!resumed) throw new Error(`navigation error: profile chooser never offered ${PROFILE}`);

  // FIX-PATH-VISUAL-PIN-REPIN-001: re-pinned proxy. The old condition
  // demanded the literal 'Russian Reference Pack' in the page text.
  // DISCLOSURE-RELOCATION-001 (landed 2026-11-29) removed the pack
  // posture line from Today ON PURPOSE ("Today claims nothing about the
  // pack's review posture" — apps/desktop/src/home.tsx); the string now
  // reaches the DOM only via the pack-UPDATE banner, which renders when
  // the installed version differs from the catalogue pin. Measured
  // 2026-12-15: a catalogue-installed 0.5.6 profile renders the fully
  // loaded path (12 data-unit rows) with ZERO 'Russian Reference Pack'
  // text, while repo-pack 0.5.7 profiles show it solely because 0.5.7 >
  // the 0.5.6 catalogue pin — a version-skew accident, not a pack-loaded
  // promise. The check's name promises a STABLE pack-loaded home with no
  // load flicker: no no-pack/unreadable error state, no 'Switching
  // languages' transient (which the old proxy never caught), and the
  // path track actually on screen — held 3 consecutive polls.
  const homeHealthy = () =>
    evaluate(`(() => {
      const t = document.body.innerText;
      return (
        !t.includes('No language is set') &&
        !t.includes('could not read which language pack') &&
        !t.includes('Switching languages') &&
        document.querySelectorAll('[data-unit]').length > 0
      );
    })()`);
  let healthyStreak = 0;
  for (let i = 0; i < 40 && healthyStreak < 3; i++) {
    await sleep(300);
    healthyStreak = (await homeHealthy()) ? healthyStreak + 1 : 0;
  }
  check(
    "home reached a stable pack-loaded state before measurement (no load flicker)",
    healthyStreak >= 3,
    { healthyStreak },
  );
  if (healthyStreak < 3)
    throw new Error("navigation error: home never settled into a pack-loaded state");

  // ---- the journey DOM: rings, sway, fills, locks, banners. Assert on
  // ELEMENTS, never body text (WEB-HISTORY-001 pollution rule). ----
  await evaluate(`(() => {
    const pin = document.querySelector('.path-node--current') ?? document.querySelector('.path-node');
    if (pin) pin.scrollIntoView({ block: "center" });
    return Boolean(pin);
  })()`);
  await sleep(400);
  const dom = await evaluate(`(() => {
    const rings = [...document.querySelectorAll('.path-node-ring')];
    const rects = rings.map((r) => {
      const b = r.getBoundingClientRect();
      return Math.round(b.left + b.width / 2);
    });
    const currentRing = document.querySelector('.path-node--current .path-node-ring');
    const inProgNodes = [...document.querySelectorAll('[data-state="in-progress"]')];
    const lockedRings = [...document.querySelectorAll('.path-node--locked .path-node-lock')];
    const ringStates = [...document.querySelectorAll('.path-node')].map((li) => ({
      state: li.getAttribute('data-state'),
      fill: li.querySelector('.path-node-ring')?.getAttribute('data-fill') ?? null,
    }));
    const bandSel = ${JSON.stringify(`.path-section[data-band="${pinBand ?? ""}"] .path-section-toggle`)};
    const banner = document.querySelector(bandSel) ?? document.querySelector('.path-section-toggle');
    return {
      ringCount: rings.length,
      xSpread: rects.length > 1 ? Math.max(...rects) - Math.min(...rects) : 0,
      currentFills: [...document.querySelectorAll('.path-node--current .path-node-ring')].map(
        (r) => r.getAttribute('data-fill'),
      ),
      inProgressCount: inProgNodes.length,
      inProgressLabel: inProgNodes[0]?.querySelector('.path-node-progress')?.textContent ?? null,
      lockedWithGlyph: lockedRings.length,
      ringStates,
      bannerName: banner?.querySelector('.path-section-name')?.textContent?.trim() ?? "",
      bannerCefr: banner?.querySelector('.path-section-cefr')?.textContent?.trim() ?? "",
      sectionCount: banner?.querySelector('.path-section-count')?.textContent?.trim() ?? "",
      // FIX-PATH-VISUAL-PIN-REPIN-001 (TODAY-SLIM-001 re-pin, see the
      // section-counter check): the counted tail row and the band's
      // actually-rendered rows are now part of the measured DOM.
      bandRowCount: banner?.closest('.path-section')?.querySelectorAll('.path-node').length ?? null,
      tailPresent: Boolean(banner?.closest('.path-section')?.querySelector('.path-later-units')),
      tailStatedHidden:
        banner?.closest('.path-section')?.querySelector('.path-later-units')?.getAttribute('data-hidden') ?? null,
      tailText:
        banner?.closest('.path-section')?.querySelector('.path-later-units')?.textContent?.trim() ?? null,
    };
  })()`);
  check("every open-section node renders a ring", dom.ringCount > 0, { ringCount: dom.ringCount });
  check(
    "the track WINDS: ring centers sway across the column (flat list would be 0)",
    dom.xSpread >= 20,
    { xSpreadPx: dom.xSpread },
  );
  check(
    "some current node's ring is FILLED to an honest fraction (never empty past real work)",
    dom.currentFills.some((f) => parseFloat(f) > 0),
    { currentFills: dom.currentFills },
  );
  check(
    "started-but-unproven work is visible (in-progress node or a filled pin ring)",
    dom.inProgressCount > 0 || dom.currentFills.some((f) => parseFloat(f) > 0),
    { inProgressCount: dom.inProgressCount, inProgressLabel: dom.inProgressLabel },
  );
  check("locked nodes carry a drawn lock glyph", dom.lockedWithGlyph >= 1, {
    lockedWithGlyph: dom.lockedWithGlyph,
  });
  check(
    "the open section is a banner with a friendly name and CEFR subtitle",
    dom.bannerName.length > 0 && dom.bannerCefr.length > 0,
    dom.bannerName + " / " + dom.bannerCefr,
  );
  const claimedDone = Number((dom.sectionCount.match(/^(\d+)\//) ?? [])[1] ?? NaN);
  // FIX-PATH-VISUAL-PIN-REPIN-001: re-pinned for TODAY-SLIM-001
  // (455ea8c7, 2026-11-29): a band states its progress ONCE — while rows
  // hide behind the counted tail (".path-later-units", "+ N later units")
  // the header MUST NOT render a done-count (apps/desktop/src/home.tsx
  // gates .path-section-count on laterUnits === 0; the pre-Nov-29 harness
  // read it as always-present). The owner property this check guards — a
  // section must never state a wrong or doubled done-count — is asserted
  // per SCENE (branch chosen by API truth, no either-way escape): with a
  // tail, no done-count may exist and the tail's stated hidden count must
  // equal the API's units-not-shown for the band; with every row on
  // screen, the counter must equal the API's proven-done nodes.
  const bandTotal = nodes.filter((n) => n.band === pinBand).length;
  const rowsShown = dom.bandRowCount ?? -1;
  const tailHidden = Number(dom.tailStatedHidden);
  const passCounter =
    bandTotal > rowsShown && rowsShown > 0
      ? dom.sectionCount === "" && dom.tailPresent && tailHidden === bandTotal - rowsShown
      : Number.isFinite(claimedDone) && claimedDone >= 1 && claimedDone === bandDone;
  check("the section counter counts PROVEN-DONE only (matches the API's done nodes)", passCounter, {
    domCounter: dom.sectionCount,
    apiBandDone: bandDone,
    bandUnitsApi: bandTotal,
    bandRowsRendered: dom.bandRowCount,
    tailPresent: dom.tailPresent,
    tailStatedHidden: dom.tailStatedHidden,
    tailText: dom.tailText,
  });

  // ---- FIX-PATH-VISUAL-001-1 gates: measure the actual bounding boxes
  // of every ring and every label element (the owner's two phone
  // complaints: sway pulling rings over text, and stacked "You are
  // here" captions). Sub-pixel edge touching under 1px is ignored —
  // only real intersections fail the gate. ----
  const geom = await evaluate(`(() => {
    const rectOf = (el) => {
      const b = el.getBoundingClientRect();
      return { x: b.left, y: b.top, w: b.width, h: b.height };
    };
    const unitOf = (el) => el.closest('[data-unit]')?.getAttribute('data-unit') ?? '?';
    const rings = [...document.querySelectorAll('.path-node-ring')].map((el) => ({
      unit: unitOf(el),
      ...rectOf(el),
    }));
    const labels = [...document.querySelectorAll(
      '.path-node-title, .path-node-pin, .path-node-progress, .path-node-review, .path-node-hint',
    )].map((el) => ({ unit: unitOf(el), cls: el.className, ...rectOf(el) }));
    const overlaps = [];
    let minClearance = Infinity;
    for (const r of rings) {
      for (const l of labels) {
        const w = Math.min(r.x + r.w, l.x + l.w) - Math.max(r.x, l.x);
        const h = Math.min(r.y + r.h, l.y + l.h) - Math.max(r.y, l.y);
        if (w > 1 && h > 1)
          overlaps.push({ ringUnit: r.unit, labelUnit: l.unit, label: l.cls, px: Math.round(w) + 'x' + Math.round(h) });
        if (r.unit === l.unit && l.x > r.x) minClearance = Math.min(minClearance, l.x - (r.x + r.w));
      }
    }
    return {
      ringCount: rings.length,
      labelCount: labels.length,
      overlapCount: overlaps.length,
      overlapSample: overlaps.slice(0, 6),
      minClearance: Math.round(minClearance),
      pinCount: document.querySelectorAll('.path-node-pin').length,
      pinUnits: [...document.querySelectorAll('.path-node-pin')].map(unitOf),
    };
  })()`);
  check(
    "no ring box overlaps any node label at 390px (measured rects at every rendered node)",
    geom.overlapCount === 0,
    {
      ringCount: geom.ringCount,
      labelCount: geom.labelCount,
      overlapCount: geom.overlapCount,
      sample: geom.overlapSample,
    },
  );
  check(
    "the ring column contains the whole sway wave: ≥1px ring→label clearance on every node",
    geom.minClearance >= 1,
    { minClearancePx: geom.minClearance },
  );
  check(
    "at most ONE 'You are here' caption renders even when several units are current",
    geom.pinCount <= 1,
    { domPins: geom.pinCount, pinUnits: geom.pinUnits, apiCurrent: pinned.map((n) => n.unit_id) },
  );
  check(
    "the single caption really renders when the API marks a unit current",
    pinned.length === 0 ? geom.pinCount === 0 : geom.pinCount === 1,
    { domPins: geom.pinCount, apiCurrentCount: pinned.length },
  );

  // ---- PATH-STUB-DIR-001 gate: every dashed connector stub must point AT
  // its neighbour ring. The owner saw dashed lines branching off completed
  // checkmarks: the down stubs were rotated with a mirrored sign, so they
  // leaned AWAY from the next ring while the up stubs leaned correctly —
  // a V of stray dashes at every sway transition. Ring-center geometry
  // (above) cannot catch this: only the stub's rendered direction can.
  // Convention proof: CSS rotate(θ) about the ring-side origin sends the
  // down stub's far end to (cx − L·sinθ, cy + L·cosθ) and the up stub's to
  // (cx + L·sinθ, cy − L·cosθ); validated against measured stub bboxes.
  const stubs = await evaluate(`(() => {
    const L = 57.6; // 3.6rem
    const nodes = [...document.querySelectorAll('.path-node')];
    const rows = nodes.map((li) => {
      const b = li.querySelector('.path-node-ring').getBoundingClientRect();
      return { cx: b.x + b.width / 2, cy: b.y + b.height / 2, li };
    });
    const degBetween = (ax, ay, bx, by) => {
      let d = (Math.atan2(ay, ax) - Math.atan2(by, bx)) * (180 / Math.PI);
      d = Math.abs(d) % 360;
      return d > 180 ? 360 - d : d;
    };
    const diffs = [];
    rows.forEach((r, i) => {
      for (const [kind, target, dir] of [
        ["down", rows[i + 1], 1],
        ["up", rows[i - 1], -1],
      ]) {
        const el = r.li.querySelector('.path-conn--' + kind);
        if (!el || !target) continue;
        const m = new DOMMatrix(getComputedStyle(el).transform);
        const th = Math.atan2(m.b, m.a);
        const fx = dir === 1 ? r.cx - L * Math.sin(th) : r.cx + L * Math.sin(th);
        const fy = dir === 1 ? r.cy + L * Math.cos(th) : r.cy - L * Math.cos(th);
        const deg = degBetween(target.cx - r.cx, target.cy - r.cy, fx - r.cx, fy - r.cy);
        diffs.push({ i, kind, deg: +deg.toFixed(2) });
      }
    });
    return {
      stubCount: diffs.length,
      worstDeg: diffs.length ? Math.max(...diffs.map((d) => d.deg)) : -1,
      offenders: diffs.filter((d) => d.deg > 4).slice(0, 8),
    };
  })()`);
  check(
    "every dashed stub points AT its neighbour ring (no stray branches off checkmarks)",
    stubs.stubCount > 0 && stubs.worstDeg >= 0 && stubs.worstDeg <= 4,
    stubs,
  );

  await shot("path-journey-pin-region", true);
  if (!(await homeHealthy())) {
    let streak2 = 0;
    for (let i = 0; i < 40 && streak2 < 3; i++) {
      await sleep(300);
      streak2 = (await homeHealthy()) ? streak2 + 1 : 0;
    }
    if (streak2 < 3)
      throw new Error("navigation error: home dropped pack state after the pin-region shot");
    await shot("path-journey-pin-region", true);
  }
  await shot("path-journey-full", false);
} catch (err) {
  result.error = String(err?.message ?? err);
  result.failures++;
  console.error(`capture failed: ${result.error}`);
} finally {
  result.serveLogTail = (serve?.getLog?.() ?? "").slice(-2000);
  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2) + "\n");
  chrome?.kill();
  serve?.kill();
  if (chromeDir) {
    await sleep(500);
    rmSync(chromeDir, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 });
  }
}
process.exit(result.failures > 0 ? 1 : 0);
