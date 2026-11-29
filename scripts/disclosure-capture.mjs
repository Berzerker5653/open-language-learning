#!/usr/bin/env node
/**
 * DISCLOSURE-RELOCATION-001 acceptance capture (dev-only evidence tooling).
 *
 * Two modes, run against the CURRENT apps/desktop dist via lts-serve
 * (isolated data dir, headless Chrome, raw CDP — same plumbing as
 * scripts/progress-depth-capture.mjs):
 *
 *   MODE=today       Settled RU profile on Today. Proves the always-on
 *                    posture surface is GONE: zero .pack-posture elements,
 *                    no AI-generated/human-reviewed string in the rendered
 *                    body, while the normal Today surface still renders.
 *                    Captures the 390x844 first fold (visual-inspection
 *                    gate) and the 1280x800 desktop shot that becomes
 *                    docs/images/app-today.png.
 *   MODE=onboarding  Fresh data dir driven through the wizard to the pack
 *                    step. Proves the replacement disclosure exists there,
 *                    once, in plain language, inside the first fold.
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> OUT_DIR=<dir> \
 *          MODE=today|onboarding node scripts/disclosure-capture.mjs
 */
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, mkdtempSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const SERVE_BIN = resolve(process.env.SERVE_BIN ?? "");
const SERVE_DIST = resolve(process.env.SERVE_DIST ?? "");
const MODE = process.env.MODE ?? "";
if (!["today", "onboarding"].includes(MODE)) {
  console.error("MODE must be today|onboarding");
  process.exit(2);
}
for (const [name, p] of [
  ["SERVE_BIN", SERVE_BIN],
  ["SERVE_DIST", SERVE_DIST],
]) {
  if (!p || !existsSync(p)) {
    console.error(`${name} required and must exist: ${p}`);
    process.exit(2);
  }
}
const REPO = resolve(import.meta.dirname, "..");
const OUT = resolve(
  process.env.OUT_DIR ?? join(REPO, `state/evidence/DISCLOSURE-RELOCATION-001/${MODE}`),
);
mkdirSync(OUT, { recursive: true });
const PACK_ID = "org.openlanguage.ru-ru.reference";
const PROFILE = "Disclosure Capture";
const PORT = 18160 + (process.pid % 60);
const BASE = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const result = { mode: MODE, out: OUT, checks: [], failures: 0, errors: [] };
const check = (name, pass, measured) => {
  result.checks.push({ name, pass, measured });
  if (!pass) result.failures++;
  console.log(`${pass ? "PASS" : "FAIL"} ${name} — ${JSON.stringify(measured)}`);
};

const dataDir = mkdtempSync(join(tmpdir(), "lts-disclosure-data-"));

async function startServe() {
  const serve = spawn(SERVE_BIN, [`127.0.0.1:${PORT}`], {
    env: { ...process.env, LTS_DATA_DIR: dataDir, LTS_SERVE_DIST: SERVE_DIST },
    stdio: ["ignore", "pipe", "pipe"],
  });
  let log = "";
  serve.stdout.on("data", (c) => (log += c));
  serve.stderr.on("data", (c) => (log += c));
  serve.getLog = () => log;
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
let chromeDir = null;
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
  const r = await send("Runtime.evaluate", {
    expression,
    awaitPromise: true,
    returnByValue: true,
  });
  if (r.exceptionDetails)
    throw new Error(`page eval: ${r.exceptionDetails.exception?.description ?? "error"}`);
  return r.result.value;
}

async function shot(name, { beyond = false } = {}) {
  const s = await send("Page.captureScreenshot", {
    format: "png",
    captureBeyondViewport: beyond,
  });
  writeFileSync(join(OUT, `${name}.png`), Buffer.from(s.data, "base64"));
}

const clickExpr = (text) => `(() => {
  const el = [...document.querySelectorAll('button')].find((b) =>
    (b.textContent ?? '').includes(${JSON.stringify(text)}));
  if (!el) return false;
  el.scrollIntoView({ block: 'center' });
  el.click();
  return true;
})()`;

const clickByText = (text) => evaluate(clickExpr(text));

async function waitForEval(expr, limit = 20000, label = expr) {
  const start = Date.now();
  for (;;) {
    if (await evaluate(expr)) return;
    if (Date.now() - start > limit) {
      result.errors.push(`timeout: ${label}`);
      throw new Error(`timeout: ${label}`);
    }
    await sleep(150);
  }
}

try {
  serve = await startServe();

  if (MODE === "today") {
    const imp = await api("install_pack", { packId: PACK_ID });
    if (imp.status !== 200) throw new Error(`install_pack failed: ${JSON.stringify(imp)}`);
    const prof = await api("create_profile", { displayName: PROFILE });
    if (prof.status !== 200) throw new Error(`create_profile failed: ${JSON.stringify(prof)}`);
    const profileId = prof.value?.id;
    if (!profileId) throw new Error(`create_profile returned no id: ${JSON.stringify(prof)}`);
    const sw = await api("switch_pack", { profileId, packId: PACK_ID });
    if (sw.status !== 200) throw new Error(`switch_pack failed: ${JSON.stringify(sw)}`);
    result.profileId = profileId;
  }

  chromeDir = mkdtempSync(join(tmpdir(), "lts-disclosure-chrome-"));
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

  if (MODE === "today") {
    // ---- 390x844 mobile first fold: visual-inspection gate -------------
    await send("Emulation.setDeviceMetricsOverride", {
      width: 390,
      height: 844,
      deviceScaleFactor: 2,
      mobile: true,
    });
    await send("Page.navigate", { url: `${BASE}/?v=disc-m` });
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
    if (!resumed) throw new Error("profile chooser never offered the capture profile");
    // Stable-healthy home (offer/path paint settles; 3 consecutive polls).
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
    await sleep(900); // let the offer/path reads finish painting

    const posture = await evaluate(`(() => {
      const t = document.body.innerText;
      return {
        postureEls: document.querySelectorAll('.pack-posture, .pack-posture-badge').length,
        textHasAiGenerated: t.includes('AI-generated') || t.includes('AI-generated'),
        textHasHumanReviewed: /human-reviewed|human reviewed/i.test(t),
        textHasPostureNote: t.includes('written with AI help'),
        dataUnits: document.querySelectorAll('[data-unit]').length,
        hasPrompt: t.includes('What to practice now'),
      };
    })()`);
    result.todayMobile = posture;
    check(
      "TODAY-NO-POSTURE (no .pack-posture el, no posture prose)",
      posture.postureEls === 0 && !posture.textHasAiGenerated && !posture.textHasHumanReviewed,
      posture,
    );
    check(
      "TODAY-SURFACE-INTACT (plan prompt + path nodes render)",
      posture.hasPrompt && posture.dataUnits > 0,
      { hasPrompt: posture.hasPrompt, dataUnits: posture.dataUnits },
    );
    await shot("today-mobile-390x844");

    // ---- 1280x800 desktop: the docs/images/app-today.png replacement ----
    await send("Emulation.setDeviceMetricsOverride", {
      width: 1280,
      height: 800,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await send("Page.navigate", { url: `${BASE}/?v=disc-d` });
    for (let i = 0; i < 80 && !(await clickByText(`Continue`)); i++) await sleep(250);
    healthy = 0;
    for (let i = 0; i < 80 && healthy < 3; i++) {
      healthy = (await homeHealthy()) ? healthy + 1 : 0;
      await sleep(250);
    }
    if (healthy < 3) throw new Error("desktop home never went stable-healthy");
    await sleep(900);
    const desk = await evaluate(`(() => {
      const t = document.body.innerText;
      return {
        postureEls: document.querySelectorAll('.pack-posture, .pack-posture-badge').length,
        hasBannerText: /AI-generated|human-reviewed/i.test(t),
        hasPrompt: t.includes('What to practice now'),
      };
    })()`);
    result.todayDesktop = desk;
    check(
      "README-SHOT-NO-BANNER (desktop Today carries no posture surface)",
      desk.postureEls === 0 && !desk.hasBannerText && desk.hasPrompt,
      desk,
    );
    await shot("today-desktop-1280x800");
  }

  if (MODE === "onboarding") {
    await send("Emulation.setDeviceMetricsOverride", {
      width: 390,
      height: 844,
      deviceScaleFactor: 2,
      mobile: true,
    });
    await send("Page.navigate", { url: `${BASE}/?v=disc-ob` });
    await waitForEval(`!!document.querySelector('#profile-name')`, 20000, "profile step");
    await evaluate(`(() => {
      const el = document.querySelector('#profile-name');
      const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
      setter.call(el, '${PROFILE}');
      el.dispatchEvent(new window.Event('input', { bubbles: true }));
      return true;
    })()`);
    await sleep(300);
    await waitForEval(`(${clickExpr("Create local profile")})`, 10000, "create profile click");
    await waitForEval(
      `document.body.innerText.includes('Choose a language pack')`,
      20000,
      "pack step",
    );
    await sleep(400);
    const note = await evaluate(`(() => {
      const el = document.querySelector('[data-testid="pack-content-note"]');
      if (!el) return { present: false };
      const r = el.getBoundingClientRect();
      const t = document.body.innerText;
      return {
        present: true,
        top: Math.round(r.top),
        insideFirstFold: r.top >= 0 && r.top < 844,
        text: t.split('\\n').find((l) => l.includes('written with AI help')) ?? null,
        occurrences: (t.match(/written with AI help/g) ?? []).length,
        mentionsSettings: t.includes('Settings'),
      };
    })()`);
    result.onboardingNote = note;
    check(
      "ONBOARDING-NOTE (present once, plain words, inside first fold)",
      note.present === true && note.occurrences === 1 && note.insideFirstFold === true,
      note,
    );
    await shot("onboarding-packs-390x844");
  }

  writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2));
  console.log(`CAPTURE ${result.failures === 0 ? "GREEN" : "RED"} (${OUT})`);
  process.exitCode = result.failures === 0 ? 0 : 1;
} catch (err) {
  result.errors.push(String(err?.message ?? err));
  try {
    writeFileSync(join(OUT, "result.json"), JSON.stringify(result, null, 2));
  } catch {
    // best effort
  }
  console.error(`CAPTURE ERROR: ${err?.message ?? err}`);
  if (serve?.getLog) console.error(serve.getLog().slice(-1500));
  process.exitCode = 2;
} finally {
  chrome?.kill();
  serve?.kill();
}
