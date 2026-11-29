#!/usr/bin/env node
/**
 * PROGRESS-DEPTH-001 acceptance capture (dev-only evidence tooling).
 *
 * Day-1 learner at a 390x844 viewport on the Progress tab, real engine
 * (lts-serve over an isolated data dir, headless Chrome, raw CDP — same
 * plumbing as scripts/feel-progress-capture.mjs). Measures the APP-REVIEW
 * F4 wall:
 *
 *   BODY   Progress body innerText length (the 29 KB wall) — before/after
 *          ratio is the card's headline number (target: after < 1/3 before).
 *   BANDS  only bands with a started goal (any dimension state/best_state
 *          past `unseen`) render expanded; untouched bands render as a
 *          one-line <details> header (data-band-state="collapsed").
 *   TILES  the two WritingMetersStrip spans must not render flush: a
 *          visible separator (gap px between the spans' boxes or an
 *          explicit separator element).
 *
 * The RED-vs-GREEN diff of before/result.json and after/result.json, both
 * produced by this one script, is the card's proof.
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> OUT_DIR=<dir> \
 *          node scripts/progress-depth-capture.mjs
 */
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, mkdtempSync, existsSync, rmSync } from "node:fs";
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
const OUT = resolve(process.env.OUT_DIR ?? join(REPO, "state/evidence/PROGRESS-DEPTH-001/after"));
mkdirSync(OUT, { recursive: true });
const PACK_ID = "org.openlanguage.ru-ru.reference";
const PROFILE = "Progress Depth";
const VW = 390;
const VH = 844;
const PORT = 18100 + (process.pid % 60);
const BASE = `http://127.0.0.1:${PORT}`;

const result = { viewport: `${VW}x${VH}`, out: OUT, checks: [], failures: 0 };
const check = (name, pass, measured) => {
  result.checks.push({ name, pass, measured });
  if (!pass) result.failures++;
  console.log(`${pass ? "PASS" : "FAIL"} ${name} — ${JSON.stringify(measured)}`);
};

const dataDir = mkdtempSync(join(tmpdir(), "lts-progress-depth-data-"));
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
      // not up yet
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
  const imp = await api("install_pack", { packId: PACK_ID });
  if (imp.status !== 200) throw new Error(`install_pack failed: ${JSON.stringify(imp)}`);
  const prof = await api("create_profile", { displayName: PROFILE });
  if (prof.status !== 200) throw new Error(`create_profile failed: ${JSON.stringify(prof)}`);
  const profileId = prof.value?.id;
  if (!profileId) throw new Error(`create_profile returned no id: ${JSON.stringify(prof)}`);
  const sw = await api("switch_pack", { profileId, packId: PACK_ID });
  if (sw.status !== 200) throw new Error(`switch_pack failed: ${JSON.stringify(sw)}`);
  result.profileId = profileId;

  chromeDir = mkdtempSync(join(tmpdir(), "lts-progress-depth-chrome-"));
  chrome = spawn(
    process.env.CHROME ?? "google-chrome-stable",
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-gpu",
      "--remote-debugging-port=0",
      `--user-data-dir=${chromeDir}`,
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
  function send(method, params = {}, sid = sessionId) {
    const id = nextId++;
    ws.send(JSON.stringify({ id, method, params, ...(sid ? { sessionId: sid } : {}) }));
    return new Promise((res, rej) =>
      pending.set(id, (msg) =>
        msg.error ? rej(new Error(`${method}: ${msg.error.message}`)) : res(msg.result),
      ),
    );
  }
  let sessionId = null;
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  ({ sessionId } = await send("Target.attachToTarget", { targetId, flatten: true }));
  await send("Page.enable", {});
  async function evaluate(expression) {
    const r = await send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
    });
    if (r.exceptionDetails)
      throw new Error(`page eval: ${r.exceptionDetails.exception?.description ?? "error"}`);
    return r.result.value;
  }
  async function shot(name, viewportOnly = true) {
    const s = await send("Page.captureScreenshot", {
      format: "png",
      captureBeyondViewport: !viewportOnly,
    });
    writeFileSync(join(OUT, `${name}.png`), Buffer.from(s.data, "base64"));
  }
  const clickByText = (text) =>
    evaluate(`(() => {
      const el = [...document.querySelectorAll('button')].find((b) =>
        (b.textContent ?? '').includes(${JSON.stringify(text)}));
      if (!el) return false;
      el.scrollIntoView({ block: 'center' });
      el.click();
      return true;
    })()`);

  await send("Emulation.setDeviceMetricsOverride", {
    width: VW,
    height: VH,
    deviceScaleFactor: 1,
    mobile: true,
  });

  // Enter the app through the profile chooser and wait for a stable home.
  await send("Page.navigate", { url: `${BASE}/?v=pd` });
  let resumed = false;
  for (let i = 0; i < 80 && !resumed; i++) {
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
  const homeHealthy = () =>
    evaluate(`(() => {
      const t = document.body.innerText;
      return (
        !t.includes('No language is set') &&
        !t.includes('could not read which language pack') &&
        t.includes('Russian Reference Pack') &&
        document.querySelectorAll('[data-unit]').length > 0
      );
    })()`);
  let healthy = 0;
  for (let i = 0; i < 80 && healthy < 3; i++) {
    healthy = (await homeHealthy()) ? healthy + 1 : 0;
    await sleep(250);
  }
  if (healthy < 3) throw new Error("home never went stable-healthy");

  // ------------------------------------------------------- Progress tab, day 1
  await clickByText("Progress");
  let mapSeen = false;
  for (let i = 0; i < 80 && !mapSeen; i++) {
    mapSeen = await evaluate(
      `!!document.querySelector('section[aria-label="Goal map"] [data-band]')`,
    );
    if (!mapSeen) await sleep(150);
  }
  if (!mapSeen) throw new Error("the goal map never rendered on the Progress tab");
  // Let the four Progress reads (facts, goals, rows, writing meters) land so
  // the measurement is the full day-1 page, not a mid-load slice.
  await sleep(1200);

  const body = await evaluate(`document.body.innerText`);
  result.bodyTextLength = body.length;
  result.bodyTextHead = body.slice(0, 200).replace(/\s+/g, " ");
  await shot("progress-first-fold");

  const map = await evaluate(`(() => {
    const sec = document.querySelector('section[aria-label="Goal map"]');
    if (!sec) return { present: false };
    const bands = [...sec.querySelectorAll('[data-band]')].map((b) => {
      const details = b.tagName === 'DETAILS' || b.closest('details');
      const header = b.querySelector('summary') || b.querySelector('h2');
      const goalLis = [...b.querySelectorAll('li[data-locked]')];
      const box = (b.querySelector('summary') || b.querySelector('h2'))?.getBoundingClientRect();
      return {
        band: b.getAttribute('data-band'),
        state: b.getAttribute('data-band-state') ?? (details ? 'collapsed' : 'expanded'),
        headerText: (header?.textContent ?? '').replace(/\\s+/g, ' ').trim(),
        headerLines: box ? Math.round(box.height) : null,
        // A <details> child that is closed is invisible (Chrome hides the
        // closed content subtree): checkVisibility with contentVisibilityAuto
        // is the honest probe; offsetParent lies under details content-
        // visibility. goalsShown = VISIBLE rows, goalsInMarkup = DOM.
        goalsShown: goalLis.filter(
          (li) =>
            li.checkVisibility({
              contentVisibilityAuto: true,
              opacityProperty: true,
              visibilityProperty: true,
            }),
        ).length,
        goalsInMarkup: b.querySelectorAll('[data-locked]').length,
      };
    });
    return {
      present: true,
      textLength: sec.innerText.length,
      bands,
    };
  })()`);
  result.goalMap = map;

  const tiles = await evaluate(`(() => {
    const strip = document.querySelector('[data-testid="fw-meters"]');
    if (!strip) return { present: false };
    const a = document.querySelector('[data-testid="fw-meter-attempts"]');
    const w = document.querySelector('[data-testid="fw-meter-words"]');
    const sep = strip.querySelector('.fw-meter-sep');
    const ra = a.getBoundingClientRect(), rw = w.getBoundingClientRect();
    // Same visual line: the gap is horizontal; wrapped lines: vertical gap.
    const sameLine = Math.abs(ra.bottom - rw.bottom) < 4;
    const gapPx = sameLine
      ? Math.round(rw.left - ra.right)
      : Math.round(rw.top - ra.bottom);
    const sepText = sep ? (sep.textContent ?? '').trim() : null;
    return {
      present: true,
      gapPx,
      sameLine,
      sepText,
      flush: /attempts this week\\d|week\\d+ unique/.test(strip.innerText.replace(/\\n/g, ' ')) ? true : false,
      text: strip.innerText.replace(/\\s+/g, ' ').trim(),
    };
  })()`);
  result.tiles = tiles;
  if (tiles.present) {
    await evaluate(`(() => {
      const el = document.querySelector('[data-testid="fw-meters"]');
      if (el) el.scrollIntoView({ block: 'center' });
    })()`);
    await sleep(150);
    await shot("fw-meters-tiles");
  }

  // Full-page frame so the collapsed wall (or not) is visible end to end.
  await evaluate("window.scrollTo(0, 0)");
  await sleep(150);
  await shot("progress-full", false);

  // --------------------------------------------------------------- assertions
  // These are the AFTER-state contract; on the pre-change build they are the
  // expected RED that pins the wall.
  const collapsed = map.bands.filter((b) => b.state === "collapsed");
  const expanded = map.bands.filter((b) => b.state === "expanded");
  check(
    "BANDS: every band is either expanded or a collapsed one-line header",
    map.bands.length > 0 &&
      map.bands.every((b) => b.state === "collapsed" || b.state === "expanded"),
    { bands: map.bands.map((b) => `${b.band}:${b.state}`) },
  );
  check(
    "BANDS: collapsed bands show no goal rows in the visible layout (one-line headers)",
    collapsed.every((b) => b.goalsShown === 0 && (b.headerLines ?? 999) <= 46),
    collapsed,
  );
  check(
    "BANDS: expanded bands render their goal rows",
    expanded.length > 0 ? expanded.every((b) => b.goalsShown > 0) : true,
    expanded.map((b) => `${b.band}:${b.goalsShown}`),
  );
  check(
    "TILES: the two writing meters carry a visible separator (sep rides the second clause; no flush)",
    // Wrapped clauses are separated by the line break itself; on one
    // visual line the flex gap must be real (>4px). Either way the dot
    // element must exist and the text must never run together.
    tiles.present &&
      tiles.sepText === "·" &&
      !tiles.flush &&
      (tiles.sameLine ? tiles.gapPx > 4 : tiles.gapPx >= 0),
    tiles,
  );
  check("BODY: Progress body rendered (length reported below)", result.bodyTextLength > 0, {
    bodyTextLength: result.bodyTextLength,
    goalMapTextLength: map.textLength,
  });

  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2) + "\n");
  console.log(`body innerText length: ${result.bodyTextLength} (goal map: ${map.textLength})`);
  console.log(
    result.failures === 0 ? "CAPTURE GREEN" : `CAPTURE RED (${result.failures} failing checks)`,
  );
  process.exitCode = result.failures === 0 ? 0 : 1;
} catch (err) {
  result.error = String(err?.message ?? err);
  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2) + "\n");
  console.error("harness error:", err);
  if (result.checks.length) console.log("CAPTURE RED (harness error after some checks ran)");
  process.exitCode = 1;
} finally {
  if (chrome) chrome.kill();
  if (serve) serve.kill();
  if (chromeDir) {
    try {
      rmSync(chromeDir, { recursive: true, force: true });
    } catch {
      // leaked chrome dir cleanup is best-effort
    }
  }
}
