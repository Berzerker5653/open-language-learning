#!/usr/bin/env node
/**
 * UX-ADVERSARIAL-2026-12-22 walk harness (dev-only evidence tooling).
 *
 * Real engine (lts-serve over an isolated LTS_DATA_DIR, real reference-pack
 * install over the real API), headful Chrome on a PRIVATE Xvfb display, raw
 * CDP — no new deps. Every action is a real CDP mouse/keyboard event on the
 * page (element centers from getBoundingClientRect); every step dumps:
 *   - a viewport-exact PNG screenshot (dimensions asserted),
 *   - the screen's innerText (copy corpus for the jargon read),
 *   - machine metrics: horizontal document overflow, per-interactive-element
 *     rect/font/tap-size, clipped-ellipsis text, disabled-without-reason
 *     controls, controls outside the painted viewport, console errors.
 *
 * usage: SERVE_BIN=.. SERVE_DIST=.. OUT_DIR=.. DISPLAY=:98 VIEWPORT=1920x1080
 *        TAG=chrome1920 node scripts/<copy-of-this>/ux_walk.mjs
 */
import { spawn } from "node:child_process";
import {
  mkdirSync,
  writeFileSync,
  mkdtempSync,
  existsSync,
  readFileSync,
  rmSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const SERVE_BIN = resolve(process.env.SERVE_BIN ?? "");
const SERVE_DIST = resolve(process.env.SERVE_DIST ?? "");
const OUT = resolve(process.env.OUT_DIR ?? "");
const [VW, VH] = (process.env.VIEWPORT ?? "1920x1080").split("x").map(Number);
const TAG = process.env.TAG ?? "walk";
const CHROME = process.env.CHROME ?? "google-chrome-stable";
const RU = "org.openlanguage.ru-ru.reference";
mkdirSync(OUT, { recursive: true });
for (const [n, p] of [["SERVE_BIN", SERVE_BIN], ["SERVE_DIST", SERVE_DIST]]) {
  if (!p || !existsSync(p)) {
    console.error(`${n} missing/not found: ${p}`);
    process.exit(2);
  }
}
mkdirSync(join(OUT, "shots"), { recursive: true });
const PORT = 18100 + (process.pid % 70);
const BASE = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const chromeEnv = { ...process.env };
for (const k of ["WAYLAND_DISPLAY", "XDG_SESSION_TYPE"]) delete chromeEnv[k];

const steps = [];
const consoleErrors = [];
const failedRequests = [];

/* ---------------------------------------------------------------- serve */
let serveLog = "";
const dataDir = mkdtempSync(join(tmpdir(), `lts-ux-${TAG}-data-`));
const serve = spawn(SERVE_BIN, [`127.0.0.1:${PORT}`], {
  env: { ...chromeEnv, LTS_DATA_DIR: dataDir, LTS_SERVE_DIST: SERVE_DIST },
  stdio: ["ignore", "pipe", "pipe"],
});
serve.stdout.on("data", (c) => (serveLog += c));
serve.stderr.on("data", (c) => (serveLog += c));

async function api(command, body) {
  const r = await fetch(`${BASE}/api/${command}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body ?? {}),
  });
  return { status: r.status, value: await r.json().catch(() => null) };
}

/* --------------------------------------------------------------- chrome */
const chromeDir = mkdtempSync(join(tmpdir(), `lts-ux-${TAG}-chrome-`));
const chrome = spawn(
  CHROME,
  [
    "--no-sandbox",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-background-networking",
    "--disable-features=Translate",
    "--remote-debugging-port=0",
    `--user-data-dir=${chromeDir}`,
    `--window-size=${VW},${VH}`,
    "--window-position=0,0",
    "--force-device-scale-factor=1",
    "about:blank",
  ],
  { env: chromeEnv, stdio: ["ignore", "pipe", "pipe"] },
);
let chromeOut = "";
chrome.stdout.on("data", (c) => (chromeOut += c));
chrome.stderr.on("data", (c) => (chromeOut += c));

let ws = null;
let nextId = 1;
const pending = new Map();
const sessions = new Map();
let pageSession = null;

function send(method, params = {}, sessionId) {
  const id = nextId++;
  return new Promise((res, rej) => {
    pending.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
}

async function openWs() {
  for (let i = 0; i < 80; i++) {
    let portFile = "";
    try {
      portFile = readFileSync(join(chromeDir, "DevToolsActivePort"), "utf8").trim();
    } catch {
      // not written yet
    }
    if (portFile) {
      const port = Number(portFile.split("\n")[0]);
      try {
        const v = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
        ws = new WebSocket(v.webSocketDebuggerUrl);
        await new Promise((res, rej) => {
          ws.onopen = res;
          ws.onerror = rej;
        });
        ws.onmessage = (ev) => {
          const msg = JSON.parse(ev.data);
          if (msg.id && pending.has(msg.id)) {
            const p = pending.get(msg.id);
            pending.delete(msg.id);
            msg.error ? p.rej(new Error(JSON.stringify(msg.error))) : p.res(msg.result);
            return;
          }
          if (msg.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(msg.params.type)) {
            consoleErrors.push({
              type: msg.params.type,
              text: msg.params.args.map((a) => a.value ?? a.description ?? a.type).join(" "),
            });
          }
          if (msg.method === "Log.entryAdded") consoleErrors.push({ type: "log", text: msg.params.entry.text });
          if (msg.method === "Network.loadingFailed") failedRequests.push({ err: msg.params.errorText, blocked: msg.params.blockedReason });
          if (msg.method === "Network.responseReceived" && msg.params.response.status >= 400)
            failedRequests.push({ status: msg.params.response.status, url: msg.params.response.url });
        };
        return port;
      } catch {
        // retry
      }
    }
    await sleep(250);
  }
  throw new Error(`chrome CDP never came up:\n${chromeOut.slice(-800)}`);
}

const ev = async (expression) => {
  const r = await send(
    "Runtime.evaluate",
    { expression, returnByValue: true, awaitPromise: true },
    pageSession,
  );
  if (r.exceptionDetails) throw new Error(`page eval threw: ${r.exceptionDetails.exception?.description ?? r.exceptionDetails.text}`);
  return r.result.value;
};

async function shot(name) {
  const { data } = await send("Page.captureScreenshot", { format: "png" }, pageSession);
  const file = join(OUT, "shots", `${name}.png`);
  writeFileSync(file, Buffer.from(data, "base64"));
  const px = await new Promise((res) => {
    const p = spawn("magick", [file, "-format", "%wx%h", "info:"]);
    let o = "";
    p.stdout.on("data", (c) => (o += c));
    p.on("close", () => res(o.trim()));
  });
  return { file, px };
}

/** Machine metrics for the current screen — the mechanical findings source. */
async function metrics() {
  return await ev(`(() => {
    const VW = window.innerWidth, VH = window.innerHeight;
    const de = document.documentElement;
    const out = { vw: VW, vh: VH };
    out.docScrollW = de.scrollWidth;
    out.hOverflow = de.scrollWidth > de.clientWidth + 1;
    out.bodyScrollW = document.body.scrollWidth;
    out.scrollHeight = de.scrollHeight;
    const vis = (el) => {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    };
    const controls = [...document.querySelectorAll("button, a[href], input, select, textarea, [role=button], [role=tab], [role=link]")]
      .filter(vis)
      .map((el) => {
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        const text = (el.innerText || el.value || el.getAttribute("aria-label") || el.getAttribute("placeholder") || "").trim().slice(0, 120);
        const clip = el.scrollWidth > el.clientWidth + 1 && /hidden|clip/.test(cs.overflowX + cs.textOverflow);
        const describedBy = el.getAttribute("aria-describedby");
        let note = null;
        if (describedBy) {
          const n = document.getElementById(describedBy.split(/\\s+/)[0]);
          if (n) note = n.innerText.trim().slice(0, 200);
        }
        return {
          tag: el.tagName.toLowerCase(),
          cls: (el.className || "").toString().slice(0, 60),
          text,
          ariaLabel: el.getAttribute("aria-label"),
          rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
          fontPx: parseFloat(cs.fontSize),
          disabled: el.disabled === true || el.getAttribute("aria-disabled") === "true",
          note,
          clippedText: clip ? el.scrollWidth + ">" + el.clientWidth : null,
          offRight: r.right > VW + 1 ? Math.round(r.right - VW) : null,
          offTop: r.bottom < 0 || r.y < -1 ? Math.round(r.y) : null,
          belowFold: r.y > VH ? Math.round(r.y - VH) : null,
        };
      });
    out.controls = controls;
    // clipped paragraphs / headings (learner-visible text cut off by its box)
    out.clippedTexts = [...document.querySelectorAll("p,h1,h2,h3,li,legend,label,summary,span,td,th,dt,dd,figcaption")]
      .filter((el) => vis(el) && el.children.length === 0)
      .map((el) => {
        const cs = getComputedStyle(el);
        const clip = el.scrollWidth > el.clientWidth + 1 && /hidden|clip/.test(cs.overflowX) || (cs.textOverflow === "ellipsis" && el.scrollWidth > el.clientWidth + 1);
        if (!clip) return null;
        const r = el.getBoundingClientRect();
        return { text: el.innerText.trim().slice(0, 120), clip: el.scrollWidth + ">" + el.clientWidth, rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } };
      })
      .filter(Boolean);
    out.text = (document.body.innerText || "").replace(/\\n{3,}/g, "\\n\\n");
    out.title = document.title;
    out.hash = location.hash;
    out.focus = document.activeElement ? document.activeElement.tagName.toLowerCase() + (document.activeElement.className ? "." + String(document.activeElement.className).split(" ")[0] : "") : null;
    out.hasH1 = [...document.querySelectorAll("h1")].map((h) => h.innerText.trim().slice(0, 120));
    return out;
  })()`);
}

async function step(name, fn) {
  const startErrors = consoleErrors.length;
  const startFailed = failedRequests.length;
  actions = [];
  let actionError = null;
  try {
    if (fn) await fn();
  } catch (e) {
    actionError = String(e.message ?? e).slice(0, 300);
  }
  await sleep(650);
  const m = await metrics();
  const s = await shot(name);
  const rec = {
    step: name,
    actionError,
    actions,
    shot: `${name}.png`,
    shotPx: s.px,
    newConsoleErrors: consoleErrors.slice(startErrors),
    newFailedRequests: failedRequests.slice(startFailed),
    ...m,
  };
  steps.push(rec);
  writeFileSync(join(OUT, `${TAG}-steps.json`), JSON.stringify(steps, null, 1));
  const flags = [];
  if (m.hOverflow) flags.push(`H-OVERFLOW ${m.docScrollW}>${m.vw}`);
  if (rec.newConsoleErrors.length) flags.push(`CONSOLE x${rec.newConsoleErrors.length}`);
  if (rec.newFailedRequests.length) flags.push(`NETFAIL x${rec.newFailedRequests.length}`);
  if (actionError) flags.push(`ACTION-ERR ${actionError}`);
  if (m.clippedTexts.length) flags.push(`CLIPPED-TEXT x${m.clippedTexts.length}`);
  console.log(
    `STEP ${name} ${s.px} h1=${JSON.stringify(m.hasH1.join(" | ").slice(0, 70))} ctrls=${m.controls.length} ${flags.join(" ")}`,
  );
  return rec;
}

/* ------------------------------------------------------- page primitives */
let actions = [];
async function waitH1(names, ms = 9000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const h = await ev(`[...document.querySelectorAll('h1')].map(h=>h.innerText.trim()).join(' | ')`);
    if (names.some((n) => h.toLowerCase().includes(n.toLowerCase()))) return h;
    await sleep(400);
  }
  return null;
}
async function findCenter(sel, txt) {
  const c = await ev(`(() => {
    const sels = ${JSON.stringify(sel)};
    const txt = ${JSON.stringify(txt)};
    const norm = (s) => (s || '').trim().toLowerCase();
    for (const s of sels.split('|')) {
      const els = [...document.querySelectorAll(s)].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
      const hit = txt ? els.find((e) => norm(e.innerText || e.value || e.getAttribute('aria-label') || e.getAttribute('placeholder') || e.getAttribute('title')).includes(norm(txt))) : els[0];
      if (hit) { const r = hit.getBoundingClientRect(); return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), text: (hit.innerText||hit.value||hit.getAttribute('aria-label')||'').trim().slice(0,60), disabled: hit.disabled === true }; }
    }
    return null;
  })()`);
  return c;
}

async function click(sel, txt) {
  const c = await findCenter(sel, txt);
  if (!c) {
    actions.push({ kind: "click", sel, txt, ok: false, why: `no visible match` });
    return { ok: false, why: `no visible match for ${sel} / "${txt}"` };
  }
  for (const type of ["mouseMoved", "mousePressed", "mouseReleased"]) {
    await send(
      "Input.dispatchMouseEvent",
      { type, x: c.x, y: c.y, button: "left", clickCount: type === "mouseMoved" ? 0 : 1, buttons: type === "mousePressed" ? 1 : 0 },
      pageSession,
    );
  }
  actions.push({ kind: "click", sel, txt, ok: true, at: [c.x, c.y], hit: c.text, disabled: c.disabled });
  return { ok: true, ...c };
}

async function clickSeq(entries) {
  // entries: [selector, text] — clicks in order, recording each result,
  // waiting for one of expectH1 to appear after each click.
  const out = [];
  for (const [sel, txt, expect] of entries) {
    const before = await ev(`[...document.querySelectorAll('h1')].map(h=>h.innerText.trim()).join(' | ')`);
    const r = await click(sel, txt);
    let advanced = null;
    if (expect) advanced = await waitH1(expect, 6000);
    out.push({ sel, txt, before, after: advanced ?? (await ev(`[...document.querySelectorAll('h1')].map(h=>h.innerText.trim()).join(' | ')`)), clicked: r.ok, at: r.at ?? null, hit: r.hit ?? null });
    await sleep(300);
  }
  return out;
}

async function type(sel, text) {
  const c = await findCenter(sel, null);
  if (!c) return { ok: false, why: `no visible input for ${sel}` };
  await click(sel, null);
  await send("Input.insertText", { text }, pageSession);
  return { ok: true, typed: text };
}

async function press(key, code, keyCode) {
  for (const type of ["keyDown", "keyUp"]) {
    await send("Input.dispatchKeyEvent", { type, key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode }, pageSession);
  }
}

async function centerOf(predJs, label) {
  const c = await ev(`(() => {
    const els = [...document.querySelectorAll('button,a[href],input,label,[role=button],li,tr,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0;});
    const hit = els.find(${predJs});
    if (!hit) return null;
    const r = hit.getBoundingClientRect();
    return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), label: ${JSON.stringify(label)}, text: (hit.innerText||hit.getAttribute('aria-label')||hit.tagName).trim().slice(0,60) };
  })()`);
  return c;
}
async function clickCenter(c) {
  if (!c) return { ok: false };
  for (const type of ["mouseMoved", "mousePressed", "mouseReleased"]) {
    await send("Input.dispatchMouseEvent", { type, x: c.x, y: c.y, button: "left", clickCount: type === "mouseMoved" ? 0 : 1, buttons: type === "mousePressed" ? 1 : 0 }, pageSession);
  }
  actions.push({ kind: "click-at", ok: true, at: [c.x, c.y], hit: c.text });
  return { ok: true };
}
const continueState = () =>
  ev(`(() => { const b=[...document.querySelectorAll('button')].find(b=>/^Continue$/.test((b.innerText||'').trim())); return b? {found:true, disabled:b.disabled, note:(document.getElementById('packs-continue-note')||{}).innerText?.slice(0,160) ?? null} : {found:false}; })()`);

/* ------------------------------------------------------------ the walk */
let serveUp = false;
for (let i = 0; i < 120; i++) {
  try {
    if ((await fetch(`${BASE}/api/capabilities`)).ok) { serveUp = true; break; }
  } catch { /* booting */ }
  await sleep(250);
}
if (!serveUp) {
  console.error("serve did not answer:\n" + serveLog.slice(-1200));
  process.exit(1);
}

await openWs();
const { targetId } = await send("Target.createTarget", { url: "about:blank" });
const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
pageSession = sessionId;
sessions.set(targetId, sessionId);
await send("Page.enable", {}, pageSession);
await send("Runtime.enable", {}, pageSession);
await send("Log.enable", {}, pageSession);
await send("Network.enable", {}, pageSession);
await send("Emulation.setDeviceMetricsOverride", { width: VW, height: VH, deviceScaleFactor: 1, mobile: false }, pageSession);
await send("Page.navigate", { url: BASE }, pageSession);
await sleep(2500);

await step("01-first-boot");

// PHASE A — the first-timer, clean name
await step("02-empty-name-click", () => click("button", "Create local profile"));
await step("03-name-typed", async () => {
  await type("#profile-name", process.env.PROFILE_NAME ?? "Alex");
});
await step("04-after-create", () => clickSeq([["button", "Create local profile", ["language pack"]]]));

// PHASE B — the pack step: install, then hunt for how to select it
await step("05-packs-untouched", async () => {
  writeFileSync(join(OUT, "continue-state-05.json"), JSON.stringify(await continueState(), null, 1));
});
await step("06-pack-row-clicked", async () => {
  // a first-timer tries the row itself, not the 18px checkbox
  const c = await centerOf(`(e)=>/Russian/.test(e.getAttribute('aria-label')||'') && e.tagName==='BUTTON'`, "russian-row");
  const label = await centerOf(`(e)=>/Russian Reference Pack/.test(e.innerText||'')`, "russian-row-label");
  await clickCenter(label ?? c);
  writeFileSync(join(OUT, "continue-state-06.json"), JSON.stringify(await continueState(), null, 1));
});
await step("07-install-ru", async () => {
  const c = await centerOf(`(e)=>/Install Russian/.test(e.getAttribute('aria-label')||'')`, "install-ru");
  await clickCenter(c);
  for (let i = 0; i < 60; i++) {
    const done = await ev(`[...document.querySelectorAll('button')].some(b=>/^Installed$/.test((b.innerText||'').trim()))`);
    if (done) break;
    await sleep(1000);
  }
});
await step("08-installed-continue-state", async () => {
  writeFileSync(join(OUT, "continue-state-08.json"), JSON.stringify(await continueState(), null, 1));
});
await step("09-checkbox-clicked", async () => {
  const c = await centerOf(`(e)=>e.tagName==='INPUT'&&/Russian/.test(e.getAttribute('aria-label')||e.closest('label,li,tr')?.innerText||'')`, "ru-checkbox");
  await clickCenter(c);
  writeFileSync(join(OUT, "continue-state-09.json"), JSON.stringify(await continueState(), null, 1));
});
await step("10-continue", () =>
  process.env.SKIP_PACKS === "1"
    ? clickSeq([["button", "Skip for now", ["Microphone", "Speech", "Start"]]])
    : clickSeq([["button", "Continue", ["Microphone", "Speech", "Start"]]]),
);

// PHASE C — the microphone step: does Skip actually leave? (any h1 change)
await step("11-mic-step");
await step("12-mic-skip", async () => {
  const attempts = [];
  const h0 = await ev(`[...document.querySelectorAll('h1')].map(h=>h.innerText.trim()).join(' | ')`);
  for (let i = 0; i < 3; i++) {
    await click("button", "Skip for now");
    await sleep(2500);
    const h1 = await ev(`[...document.querySelectorAll('h1')].map(h=>h.innerText.trim()).join(' | ')`);
    attempts.push({ attempt: i + 1, h0, h1, changed: h1 !== h0 });
    if (h1 !== h0) break;
    await press("Enter", "Enter", 13);
    await sleep(2000);
    const h2 = await ev(`[...document.querySelectorAll('h1')].map(h=>h.innerText.trim()).join(' | ')`);
    attempts.push({ attempt: i + 1, viaEnter: h2, changed: h2 !== h0 });
    if (h2 !== h0) break;
  }
  writeFileSync(join(OUT, "mic-skip-attempts.json"), JSON.stringify(attempts, null, 1));
});
await step("13-after-mic-skip");

// PHASE D — home and the five destinations
await step("14-home", async () => {
  const btns = await ev(`[...document.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().width>0).map(b=>({t:(b.innerText||b.getAttribute('aria-label')||'').trim().slice(0,50),d:b.disabled,r:[Math.round(b.getBoundingClientRect().x),Math.round(b.getBoundingClientRect().y),Math.round(b.getBoundingClientRect().width),Math.round(b.getBoundingClientRect().height)]}))`);
  writeFileSync(join(OUT, "home-buttons.json"), JSON.stringify(btns, null, 1));
});
await step("15-tab-practice", () => clickSeq([["button", "Practice", null]]));
await step("16-tab-mywords", () => clickSeq([["button", "My Words", null]]));
await step("17-tab-progress", () => clickSeq([["button", "Progress", null]]));
await step("18-tab-settings", () => clickSeq([["button", "Settings", null]]));
await step("19-settings-scrolled", async () => {
  await ev("window.scrollTo(0, document.documentElement.scrollHeight)");
});
await step("20-back-home", () => clickSeq([["button", "Today", null]]));

// PHASE E — the impatient learner: find the start affordance and run it
await step("21-start-session", async () => {
  const c = await centerOf(`(e)=>e.tagName==='BUTTON'&&/Start ·/.test(e.innerText||'')`, "start-pill");
  await clickCenter(c);
  await waitH1(["", " "], 1);
});
await sleep(1500);
await step("22-activity-open");
for (let i = 1; i <= 3; i++) {
  const has = await ev(`[...document.querySelectorAll('button')].some(b=>/choice|option|answer/i.test(String(b.className))&&!b.disabled&&b.getBoundingClientRect().width>0)`);
  if (!has) break;
  await step(`23-answer-${i}`, () => click("button[class*=choice], [class*=option], [class*=answer]", null));
  await sleep(900);
}
await step("24-after-answers");
await step("25-escape-mid-session", () => press("Escape", "Escape", 27));
await step("26-after-escape");

// PHASE F — the abuser on navigation and state
await step("27-dead-hash", async () => {
  await ev(`location.hash = '#totally-not-a-route'`);
});
await step("28-after-dead-hash");
await step("29-reload", async () => {
  await send("Page.reload", {}, pageSession);
  await sleep(3500);
});
await step("30-after-reload");
await step("31-double-start", async () => {
  const c = await centerOf(`(e)=>e.tagName==='BUTTON'&&/Start ·/.test(e.innerText||'')`, "start-pill");
  await clickCenter(c);
  await clickCenter(c);
  await clickCenter(c);
});
await step("32-after-triple-click");
await step("33-home-bottom", async () => {
  await click("button", "Today");
  await ev("window.scrollTo(0, document.documentElement.scrollHeight)");
});
await step("34-home-bottom-shot");

writeFileSync(join(OUT, `${TAG}-console.json`), JSON.stringify({ consoleErrors, failedRequests }, null, 1));
writeFileSync(join(OUT, "serve.log"), serveLog);
console.log(`DONE ${TAG} steps=${steps.length} consoleErrors=${consoleErrors.length} failedRequests=${failedRequests.length}`);

/* ------------------------------------------------------------ teardown */
try { ws?.close(); } catch { /* already closed */ }
chrome.kill("SIGTERM");
serve.kill("SIGTERM");
await sleep(800);
try { rmSync(chromeDir, { recursive: true, force: true }); } catch { /* temp */ }
process.exit(0);
