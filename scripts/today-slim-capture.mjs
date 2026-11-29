#!/usr/bin/env node
/**
 * TODAY-SLIM-001 visual-inspection capture (dev-only evidence tooling).
 * Proves the collapsed Today at 390x844 on the real engine (lts-serve):
 * one compact status line above the path; the frontier pill is the ONE
 * start affordance and it resolves on the first fold (zero scrolls);
 * every retired surface (plan rows, "Where to begin", the per-activity
 * list, the Worlds meter, the "Places you can go" wall, the review-count
 * copy) is absent; a band states its progress ONCE (header count XOR the
 * counted later-units row, never both); nothing locked renders above the
 * pin; the exit note rides below the path exactly once.
 * Same plumbing as mywords-add-compact-capture.mjs (lts-serve + CDP mobile).
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> OUT_DIR=<dir> \
 *          node scripts/today-slim-capture.mjs
 */
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, mkdtempSync, existsSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const SERVE_BIN = resolve(process.env.SERVE_BIN ?? "");
const SERVE_DIST = resolve(process.env.SERVE_DIST ?? "");
if (!SERVE_BIN || !existsSync(SERVE_BIN) || !SERVE_DIST || !existsSync(SERVE_DIST)) {
  console.error("SERVE_BIN and SERVE_DIST required and must exist");
  process.exit(2);
}
const REPO = resolve(import.meta.dirname, "..");
const OUT = resolve(process.env.OUT_DIR ?? join(REPO, "state/evidence/TODAY-SLIM-001"));
mkdirSync(OUT, { recursive: true });
const PACK_ID = "org.openlanguage.ru-ru.reference";
const PROFILE = "Today Slim Capture";
const PORT = 18400 + (process.pid % 60);
const BASE = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const result = { out: OUT, checks: [], failures: 0, errors: [] };
const check = (name, pass, measured) => {
  result.checks.push({ name, pass, measured });
  if (!pass) result.failures++;
  console.log(`${pass ? "PASS" : "FAIL"} ${name} — ${JSON.stringify(measured)}`);
};

const dataDir = mkdtempSync(join(tmpdir(), "lts-todayslim-data-"));
let chromeDir = null;

async function startServe() {
  const serve = spawn(SERVE_BIN, [`127.0.0.1:${PORT}`], {
    env: { ...process.env, LTS_DATA_DIR: dataDir, LTS_SERVE_DIST: SERVE_DIST },
    stdio: ["ignore", "pipe", "pipe"],
  });
  let log = "";
  serve.stdout.on("data", (c) => (log += c));
  serve.stderr.on("data", (c) => (log += c));
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch(`${BASE}/api/capabilities`);
      if (r.ok) return serve;
    } catch {
      // not up yet
    }
    await sleep(250);
  }
  throw new Error(`serve did not answer capabilities:\n${log.slice(-1200)}`);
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
let sessionId = null;
let ws = null;
let nextId = 1;
const pending = new Map();

async function send(method, params = {}, sid = sessionId) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params, ...(sid ? { sessionId: sid } : {}) }));
  return new Promise((res, rej) =>
    pending.set(id, (msg) =>
      msg.error ? rej(new Error(`${method}: ${msg.error.message}`)) : res(msg.result),
    ),
  );
}

async function evaluate(expression) {
  const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails)
    throw new Error(`page eval: ${r.exceptionDetails.exception?.description ?? "error"}`);
  return r.result.value;
}

async function shot(name, { beyond = false } = {}) {
  const s = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: beyond });
  writeFileSync(join(OUT, `${name}.png`), Buffer.from(s.data, "base64"));
}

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

  chromeDir = mkdtempSync(join(tmpdir(), "lts-todayslim-chrome-"));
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

  ws = new WebSocket(wsUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  ws.addEventListener("message", (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  });
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  ({ sessionId } = await send("Target.attachToTarget", { targetId, flatten: true }));
  await send("Page.enable", {});

  await send("Emulation.setDeviceMetricsOverride", {
    width: 390,
    height: 844,
    deviceScaleFactor: 2,
    mobile: true,
  });
  await send("Page.navigate", { url: `${BASE}/?v=todayslim` });
  let entered = false;
  for (let i = 0; i < 80 && !entered; i++) {
    await sleep(250);
    entered = await evaluate(`(() => {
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
  if (!entered) throw new Error("profile chooser never offered the capture profile");
  const homeHealthy = () =>
    evaluate(`(() => {
      const t = document.body.innerText;
      return (
        !t.includes('No language is set') &&
        !t.includes('could not read which language pack') &&
        document.querySelectorAll('[data-unit]').length > 0 &&
        document.querySelector('[data-testid="today-status"]') != null
      );
    })()`);
  let healthy = 0;
  for (let i = 0; i < 80 && healthy < 3; i++) {
    healthy = (await homeHealthy()) ? healthy + 1 : 0;
    await sleep(250);
  }
  if (healthy < 3) throw new Error("home never went stable-healthy");
  await sleep(900);

  // --- the whole first-screen audit, measured on the live DOM ---------------
  const audit = await evaluate(`(() => {
    const shown = (el) => {
      if (!el) return false;
      const cs = getComputedStyle(el);
      return cs.display !== 'none' && cs.visibility !== 'hidden';
    };
    const rect = (el) => (el ? el.getBoundingClientRect() : null);
    const onFold = (r) => !!r && r.top >= 0 && r.bottom <= 844;
    const status = document.querySelector('[data-testid="today-status"]');
    const pill = document.querySelector('[data-testid="path-start-pill"]');
    const startButtons = [...document.querySelectorAll('button')].filter((b) =>
      (b.textContent ?? '').includes('Start'));
    const h1 = document.querySelector('#main h1');
    const path = document.querySelector('[data-testid="unit-path"]');
    // band progress XOR: no open band may carry BOTH a header done-count
    // and a counted later-units row.
    const bandStates = [...document.querySelectorAll('.path-section')].map((s) => ({
      band: s.getAttribute('data-band'),
      headerCount: !!s.querySelector('.path-section-count'),
      countedTail: !!s.querySelector('.path-later-units'),
    }));
    // nothing locked above the pin (document-space tops).
    const sy = window.scrollY;
    const pin = document.querySelector('[data-testid="path-pin"]');
    const locked = [...document.querySelectorAll('[data-state="locked"]')];
    const pinTop = pin ? rect(pin).top + sy : null;
    const minLockedTop = locked.length
      ? Math.min(...locked.map((n) => rect(n).top + sy))
      : null;
    const t = document.body.innerText;
    return {
      statusCount: document.querySelectorAll('[data-testid="today-status"]').length,
      statusOnFold: onFold(rect(status)),
      statusHeight: rect(status) ? Math.round(rect(status).height) : null,
      budgetChips: [...document.querySelectorAll('.seg-btn')].map((b) => (b.textContent ?? '').trim()),
      myWordsMeter: !!document.querySelector('[data-testid="meter-my-words"]'),
      reviewChipDigits: (() => {
        const c = document.querySelector('[data-testid="review-due-chip"]');
        return c ? c.textContent.trim() : null;
      })(),
      pill: pill ? (pill.textContent ?? '').trim() : null,
      pillOnFold: onFold(rect(pill)),
      startButtons: startButtons.map((b) => (b.textContent ?? '').trim()),
      planItems: document.querySelectorAll('.plan-item').length,
      worldsMeter: !!document.querySelector('[data-testid="meter-worlds"]'),
      placesWall: t.includes('Places you can go'),
      whereToBegin: t.includes('Where to begin'),
      soloList: t.includes('one activity on its own'),
      noRunner: t.includes('no practice runner'),
      exitNotes: [...document.querySelectorAll('.session-begin-note')].length,
      bandStates,
      xorOk: bandStates.every((b) => !(b.headerCount && b.countedTail)),
      pinTop,
      minLockedTop,
      lockedBelowPin: pinTop == null || minLockedTop == null || minLockedTop > pinTop,
      order:
        !!h1 && !!status && !!path &&
        rect(h1).top < rect(status).top && rect(status).top < rect(path).top,
      noHScroll: document.documentElement.scrollWidth <= 390,
    };
  })()`);

  check("one compact status line", audit.statusCount === 1 && audit.statusOnFold, {
    count: audit.statusCount,
    onFold: audit.statusOnFold,
    heightPx: audit.statusHeight,
  });
  check("status line carries the daily goal budget chips", audit.budgetChips.length === 4, {
    chips: audit.budgetChips,
  });
  check(
    "Reviews chip (when present) is numberless",
    audit.reviewChipDigits === null || !/\d/.test(audit.reviewChipDigits),
    audit.reviewChipDigits,
  );
  check(
    "the frontier pill is the ONE start affordance",
    audit.startButtons.length === 1 && audit.pill !== null,
    { buttons: audit.startButtons, pill: audit.pill },
  );
  check(
    "one tap from app-open to Start: pill on the first fold",
    audit.pillOnFold,
    audit.pillOnFold,
  );
  check("no plan-card stack rows", audit.planItems === 0, audit.planItems);
  check(
    "Where-to-begin / solo activity list / Places wall / Worlds meter all absent",
    !audit.whereToBegin && !audit.soloList && !audit.placesWall && !audit.worldsMeter,
    {
      whereToBegin: audit.whereToBegin,
      soloList: audit.soloList,
      placesWall: audit.placesWall,
      worldsMeter: audit.worldsMeter,
    },
  );
  check("no inert 'no practice runner' prose", !audit.noRunner, audit.noRunner);
  check("band header states progress once (count XOR counted tail)", audit.xorOk, audit.bandStates);
  check("nothing locked renders above the pin", audit.lockedBelowPin, {
    pinTop: audit.pinTop,
    minLockedTop: audit.minLockedTop,
  });
  check("screen order: greeting, status line, path", audit.order, audit.order);
  check("exit note rides below the path exactly once", audit.exitNotes === 1, audit.exitNotes);
  check("no horizontal overflow at 390px", audit.noHScroll, audit.noHScroll);

  await shot("today-fold1");
  await shot("today-full", { beyond: true });

  // My Words meter placement: the count read is primed at profile entry,
  // but the entry block aborts before that prime when a capability-gated
  // read (world_state) throws — pre-existing serve-mode behavior TODAY-
  // SLIM-001 does not change. What this card DOES claim: once the count
  // is known, the meter rides INSIDE the single status line, not on a
  // separate row. Visiting My Words primes it; Today then shows it inline.
  await evaluate(`(() => {
    const el = [...document.querySelectorAll('a,button')].find((b) =>
      (b.textContent ?? '').trim() === 'My Words');
    if (el) el.click();
    return !!el;
  })()`);
  await sleep(1200);
  await evaluate(`(() => {
    const el = [...document.querySelectorAll('a,button')].find((b) =>
      (b.textContent ?? '').trim() === 'Today');
    if (el) el.click();
    return !!el;
  })()`);
  await sleep(1200);
  const meterInline = await evaluate(`(() => {
    const m = document.querySelector('[data-testid="meter-my-words"]');
    const status = document.querySelector('[data-testid="today-status"]');
    return {
      present: !!m,
      insideStatus: !!m && !!status && status.contains(m),
      statusHeight: status ? Math.round(status.getBoundingClientRect().height) : null,
    };
  })()`);
  check(
    "My Words meter rides inline in the single status line once its count is known",
    meterInline.present && meterInline.insideStatus,
    meterInline,
  );
  await shot("today-status-inline-meter");

  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2) + "\n");
  console.log(`\nchecks: ${result.checks.length - result.failures}/${result.checks.length} passed`);
  if (result.failures > 0) process.exitCode = 1;
} catch (err) {
  result.errors.push(String(err?.stack ?? err));
  mkdirSync(OUT, { recursive: true });
  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2) + "\n");
  console.error(String(err?.stack ?? err));
  process.exitCode = 1;
} finally {
  try {
    ws?.close();
  } catch {
    // already gone
  }
  chrome?.kill();
  serve?.kill();
  rmSync(dataDir, { recursive: true, force: true });
  rmSync(chromeDir ?? "/nonexistent", { recursive: true, force: true });
}
