#!/usr/bin/env node
/**
 * SETTINGS-COLLAPSE-001 visual-inspection capture (dev-only evidence tooling).
 * Proves the Settings pack-claims wall folded: the counts stay on the
 * surface, the posture caveat / review tally / sources folds ship CLOSED,
 * and opening them renders the full prose. 390x844 mobile emulation against
 * the current dist via lts-serve — same plumbing as disclosure-capture.mjs.
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> OUT_DIR=<dir> node scripts/settings-collapse-capture.mjs
 */
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, mkdtempSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const SERVE_BIN = resolve(process.env.SERVE_BIN ?? "");
const SERVE_DIST = resolve(process.env.SERVE_DIST ?? "");
if (!SERVE_BIN || !existsSync(SERVE_BIN) || !SERVE_DIST || !existsSync(SERVE_DIST)) {
  console.error("SERVE_BIN and SERVE_DIST required and must exist");
  process.exit(2);
}
const REPO = resolve(import.meta.dirname, "..");
const OUT = resolve(process.env.OUT_DIR ?? join(REPO, "state/evidence/SETTINGS-COLLAPSE-001"));
mkdirSync(OUT, { recursive: true });
const PACK_ID = "org.openlanguage.ru-ru.reference";
const PROFILE = "Collapse Capture";
const PORT = 18220 + (process.pid % 60);
const BASE = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const result = { out: OUT, checks: [], failures: 0, errors: [] };
const check = (name, pass, measured) => {
  result.checks.push({ name, pass, measured });
  if (!pass) result.failures++;
  console.log(`${pass ? "PASS" : "FAIL"} ${name} — ${JSON.stringify(measured)}`);
};

const dataDir = mkdtempSync(join(tmpdir(), "lts-scc001-data-"));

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

const clickByText = (text) =>
  evaluate(`(() => {
    const el = [...document.querySelectorAll('button')].find((b) =>
      (b.textContent ?? '').includes(${JSON.stringify(text)}));
    if (!el) return false;
    el.scrollIntoView({ block: 'center' });
    el.click();
    return true;
  })()`);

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

  const chromeDir = mkdtempSync(join(tmpdir(), "lts-scc001-chrome-"));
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
  await send("Page.navigate", { url: `${BASE}/?v=scc-m` });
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
        document.querySelectorAll('[data-unit]').length > 0
      );
    })()`);
  let healthy = 0;
  for (let i = 0; i < 80 && healthy < 3; i++) {
    healthy = (await homeHealthy()) ? healthy + 1 : 0;
    await sleep(250);
  }
  if (healthy < 3) throw new Error("home never went stable-healthy");
  await sleep(900);

  if (!(await clickByText("Settings"))) throw new Error("nav: Settings tab never appeared");
  for (let i = 0; i < 80; i++) {
    if (await evaluate(`document.body.innerText.includes('Installed packs')`)) break;
    await sleep(250);
  }
  // the claims read resolves from the installed pack files; wait for it.
  let haveClaims = false;
  for (let i = 0; i < 120 && !haveClaims; i++) {
    haveClaims = await evaluate(`!!document.querySelector('.claims')`);
    if (!haveClaims) await sleep(250);
  }
  if (!haveClaims) throw new Error("no .claims block — pack claims never rendered");
  await evaluate(`document.querySelector('.claims').scrollIntoView({ block: 'start' })`);
  await sleep(500);
  const wallClosed = await evaluate(
    `document.querySelector('.claims').getBoundingClientRect().height`,
  );
  await shot("settings-claims-closed", { beyond: true });
  const closed = await evaluate(`(() => {
    const claims = document.querySelector('.claims');
    const countsUl = claims.querySelector('ul.meta-list');
    const rows = [...countsUl.querySelectorAll('li')].map((li) => li.innerText.trim());
    const folds = [...claims.querySelectorAll('details.prose-note')];
    const firstP = folds[0]?.querySelector('p');
    // Chromium renders closed <details> bodies with content-visibility:
    // hidden (not display: none), so a rect still reports size; the honest
    // "is it actually visible to the learner" predicate is checkVisibility().
    const proseVisible =
      firstP && typeof firstP.checkVisibility === 'function'
        ? firstP.checkVisibility()
        : !!firstP && firstP.getBoundingClientRect().height > 0;
    return {
      countsVisible: countsUl.getBoundingClientRect().height > 0,
      rows,
      folds: folds.map((f) => ({
        summary: (f.querySelector(':scope > summary')?.textContent ?? '').trim(),
        open: f.open,
      })),
      proseVisibleWhileClosed: !!proseVisible,
    };
  })()`);
  check(
    "SCC-1 counts stay on the surface (visible without a tap)",
    closed.countsVisible && closed.rows.length >= 5,
    { countsVisible: closed.countsVisible, n: closed.rows.length, sample: closed.rows.slice(0, 3) },
  );
  check(
    "SCC-2 posture/tally/sources fold closed by default",
    closed.folds.length === 3 && closed.folds.every((f) => !f.open),
    closed.folds,
  );
  check(
    "SCC-3 folded prose is not visible to the learner while closed",
    closed.proseVisibleWhileClosed === false,
    { proseVisibleWhileClosed: closed.proseVisibleWhileClosed },
  );

  await evaluate(
    `(() => { document.querySelectorAll('.claims details.prose-note').forEach((d) => { d.open = true; }); return true; })()`,
  );
  await sleep(700);
  const opened = await evaluate(`(() => {
    const claims = document.querySelector('.claims');
    const p = claims.querySelector('details.prose-note p');
    const row = claims.querySelector('.posture-row');
    return {
      proseH: p ? p.getBoundingClientRect().height : -1,
      postureLabel: !!row?.querySelector('.posture-label'),
      postureValue: !!row?.querySelector('.posture-value'),
      runon: /^[a-z-]+:/.test((row?.innerText ?? '').trim()),
      notice: (claims.innerText ?? '').includes('third-party/notices/NOTICE.md'),
    };
  })()`);
  check("SCC-4 opening a fold renders the full prose", opened.proseH > 0, {
    proseH: opened.proseH,
  });
  check(
    "SCC-5 review-posture rows keep the label+value contract when open",
    opened.postureLabel && opened.postureValue && !opened.runon,
    opened,
  );
  await shot("settings-claims-open", { beyond: true });
  const wallOpened = await evaluate(
    `document.querySelector('.claims').getBoundingClientRect().height`,
  );
  result.wallPx = { closed: wallClosed, opened: wallOpened };
  check(
    "SCC-6 closed wall is materially shorter than fully-expanded",
    wallClosed < wallOpened * 0.6,
    { wallPx: result.wallPx },
  );

  await evaluate("scrollTo(0, 0)");
  await sleep(400);
  await shot("settings-first-fold");
  result.closed = closed;
  result.opened = opened;
  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2));
  console.log(result.failures ? `RESULT FAIL (${result.failures})` : "RESULT PASS");
  process.exitCode = result.failures ? 1 : 0;
} catch (err) {
  result.errors.push(String(err?.message ?? err));
  try {
    writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2));
  } catch {
    /* best-effort: result.json may be unwritable after the failure path */
  }
  console.error(`RESULT ERROR: ${err?.message ?? err}`);
  process.exitCode = 2;
} finally {
  try {
    ws?.close();
  } catch {
    /* teardown: socket already gone */
  }
  chrome?.kill("SIGKILL");
  serve?.kill("SIGKILL");
}
