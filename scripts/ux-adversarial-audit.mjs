#!/usr/bin/env node
/**
 * ADVERSARIAL-UX-2026-11-29 audit harness (dev-only evidence tooling).
 *
 * Walks the whole frontend on the real engine (lts-serve) at the two DESKTOP
 * viewports the owner cares about (1920x1080, 1366x768) as three lenses:
 *   (a) first-timer: cold onboarding wizard -> pack install -> first session,
 *       every screen captured + full visible-copy dump;
 *   (b) impatient abuser: whitespace/oversized/garbage inputs, disabled-control
 *       pokes, repeat clicks — every reaction captured;
 *   (c) jargon/dead-end reader: per-screen copy inventory (innerText, buttons
 *       +disabled state, inputs, aria text), clipping candidates (scrollWidth
 *       over hidden overflow), and disabled controls with their surrounding
 *       explanation text — all dumped to JSON for human eyes.
 *
 * The live Tauri-window pass under Xvfb (see the card's notes) mirrors this
 * walk; this harness supplies the systematic depth + exact DOM rects.
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> OUT_DIR=<dir> \
 *          node scripts/ux-adversarial-audit.mjs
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
const OUT = resolve(process.env.OUT_DIR ?? join("state/evidence/ADVERSARIAL-UX-2026-11-29"));
mkdirSync(OUT, { recursive: true });
const PACK_ID = process.env.PACK_ID ?? "org.openlanguage.ru-ru.reference";
const PORT = 18500 + (process.pid % 40);
const BASE = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = [];
const step = (m) => {
  const line = `${new Date().toISOString().slice(11, 19)} ${m}`;
  log.push(line);
  console.log(line);
};

let serve = null;
let chromeDir = null;
let ws = null;
let sessionId = null;
let pageTargetId = null;
let nextId = 1;
const pending = new Map();

async function startServe(dataDir) {
  const s = spawn(SERVE_BIN, [`127.0.0.1:${PORT}`], {
    env: { ...process.env, LTS_DATA_DIR: dataDir, LTS_SERVE_DIST: SERVE_DIST },
    stdio: ["ignore", "pipe", "pipe"],
  });
  let out = "";
  s.stdout.on("data", (c) => (out += c));
  s.stderr.on("data", (c) => (out += c));
  for (let i = 0; i < 120; i++) {
    try {
      const r = await fetch(`${BASE}/api/capabilities`);
      if (r.ok) return { serve: s, log: () => out };
    } catch {
      // not up yet
    }
    await sleep(250);
  }
  throw new Error(`serve did not answer capabilities:\n${out.slice(-1500)}`);
}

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
  step(`shot ${name}`);
}

const DUMP = `(() => {
  const shown = (el) => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden';
  };
  const t = (el) => (el?.textContent ?? '').replace(/\\s+/g, ' ').trim().slice(0, 240);
  const rect = (el) => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  const buttons = [...document.querySelectorAll('button, [role="button"]')].filter(shown).map((b) => ({
    text: t(b), disabled: b.disabled === true || b.getAttribute('aria-disabled') === 'true',
    aria: b.getAttribute('aria-label'), rect: rect(b),
    context: (b.closest('section,[aria-label],[data-testid]')?.textContent ?? '').replace(/\\s+/g,' ').trim().slice(0, 300),
  }));
  const inputs = [...document.querySelectorAll('input, textarea, select')].filter(shown).map((el) => ({
    tag: el.tagName, id: el.id, type: el.type ?? null, placeholder: el.placeholder ?? null,
    label: el.labels?.[0]?.textContent?.replace(/\\s+/g,' ').trim() ?? null, rect: rect(el),
  }));
  const clips = [...document.querySelectorAll('body *')].filter((el) => {
    if (!shown(el)) return false;
    const cs = getComputedStyle(el);
    const ox = cs.overflowX, oy = cs.overflowY;
    const clipX = el.scrollWidth > el.clientWidth + 1 && /hidden|clip/.test(ox);
    return clipX;
  }).slice(0, 40).map((el) => ({
    tag: el.tagName, cls: (el.className?.baseVal ?? String(el.className ?? '')).slice(0, 80),
    text: t(el), rect: rect(el), scrollW: el.scrollWidth, clientW: el.clientWidth,
  }));
  const hscroll = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
  // legibility (walk3): smallest rendered font sizes + sub-44px button count
  const fontSizes = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let tn, seen = 0;
  while ((tn = walker.nextNode()) && seen < 4000) {
    if (!(tn.textContent ?? '').trim()) continue;
    const el = tn.parentElement;
    if (!el || !shown(el)) continue;
    fontSizes.push(parseFloat(getComputedStyle(el).fontSize) || 16);
    seen++;
  }
  fontSizes.sort((a, b) => a - b);
  const under44 = buttons.filter((b) => b.rect[3] > 0 && b.rect[3] < 44).map((b) => ({ t: b.text.slice(0, 40), h: b.rect[3] }));
  return {
    h1: [...document.querySelectorAll('h1')].map((h) => t(h)),
    h2: [...document.querySelectorAll('h2,h3')].map((h) => t(h)).slice(0, 40),
    body: ((document.body?.innerText ?? '') + '').slice(0, 24000),
    buttons, inputs, clips, hscroll,
    legibility: {
      smallest: fontSizes.slice(0, 6),
      under13: fontSizes.filter((f) => f < 13).length,
      total: fontSizes.length,
      under44Count: under44.length,
      under44: under44.slice(0, 20),
    },
    url: location.href,
  };
})()`;

async function dump(name) {
  const d = await evaluate(DUMP);
  writeFileSync(join(OUT, `copy-${name}.json`), JSON.stringify(d, null, 1));
  step(`dump ${name} buttons=${d.buttons.length} clips=${d.clips.length} hscroll=${d.hscroll}`);
  return d;
}

async function clickByText(sel, txt, { nth = 0 } = {}) {
  const r = await evaluate(`(() => {
    const els = [...document.querySelectorAll(${JSON.stringify(sel)})].filter((b) => (b.textContent ?? '').includes(${JSON.stringify(txt)}) && b.getBoundingClientRect().width > 0);
    const el = els[${nth}];
    if (!el) return null;
    el.click();
    return (el.textContent ?? '').replace(/\\s+/g,' ').trim().slice(0, 120);
  })()`);
  step(`click ${JSON.stringify(txt)} -> ${r ?? "NO-MATCH"}`);
  return r;
}

async function waitFor(fnExpr, tries = 120, ms = 250) {
  for (let i = 0; i < tries; i++) {
    if (await evaluate(fnExpr)) return true;
    await sleep(ms);
  }
  return false;
}

async function typeInto(sel, text) {
  await evaluate(`(() => {
    const el = document.querySelector(${JSON.stringify(sel)});
    if (!el) throw new Error('no field ${sel}');
    const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
    setter.call(el, ${JSON.stringify(text)});
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
  })()`);
}

let chrome = null;
async function startChrome() {
  chromeDir = mkdtempSync(join(tmpdir(), "lts-uxaudit-chrome-"));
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
  chrome.stderr.on("data", (c) => {
    const m = /DevTools listening on (ws:\/\/\S+)/.exec(c.toString());
    if (m) wsUrl = m[1];
  });
  for (let i = 0; !wsUrl && i < 150; i++) await sleep(100);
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
}

async function newPage() {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }, null);
  const r = await send("Target.attachToTarget", { targetId, flatten: true }, null);
  pageTargetId = targetId;
  sessionId = r.sessionId;
  await send("Page.enable", {});
  await send("Runtime.enable", {});
}

const VIEWPORTS = process.env.VIEWPORT_TAG
  ? [
      { w: 1920, h: 1080, tag: "1920x1080" },
      { w: 1366, h: 768, tag: "1366x768" },
    ].filter((v) => v.tag === process.env.VIEWPORT_TAG)
  : [
      { w: 1920, h: 1080, tag: "1920x1080" },
      { w: 1366, h: 768, tag: "1366x768" },
    ];

const report = { viewports: [], notes: [] };

async function pass(vp) {
  const tag = vp.tag;
  const dataDir = mkdtempSync(join(tmpdir(), `lts-uxaudit-${tag}-`));
  const started = await startServe(dataDir);
  serve = started.serve;
  try {
    return await passInner(vp, dataDir);
  } finally {
    await new Promise((res) => {
      serve.once("close", res);
      serve.kill("SIGTERM");
      setTimeout(res, 3000);
    });
    rmSync(dataDir, { recursive: true, force: true });
  }
}

async function passInner(vp, dataDir) {
  const tag = vp.tag;
  step(`serve up for ${tag} data=${dataDir}`);
  const rec = { tag, screens: [], findings: [] };

  await newPage();
  await send("Emulation.setDeviceMetricsOverride", {
    width: vp.w,
    height: vp.h,
    deviceScaleFactor: 1,
    mobile: false,
  });
  await send("Page.navigate", { url: `${BASE}/?v=ux-${tag}` });

  const wizardUp = await waitFor(
    `!!document.body && document.body.innerText.includes('Your data stays on this device')`,
  );
  rec.screens.push({ screen: "01-privacy", wizardUp });

  // (b) abuser on the very first field: whitespace name
  await typeInto("#profile-name", "   ");
  await sleep(300);
  let d = await dump(`${tag}-01b-name-whitespace`);
  rec.screens[0].whitespaceNameDisabled =
    d.buttons.find((b) => b.text.includes("Create local profile"))?.disabled ?? null;
  await shot(`${tag}-01b-name-whitespace`);

  // (b) oversized + emoji + RTL name
  const junk = "🦊 Aa̐é\u200f漢字 ".repeat(24) + "x".repeat(200);
  await typeInto("#profile-name", junk);
  await sleep(300);
  await shot(`${tag}-01c-name-junk`);
  d = await dump(`${tag}-01c-name-junk`);
  rec.junkNameEnabled =
    d.buttons.find((b) => b.text.includes("Create local profile"))?.disabled === false;

  // (a) first-timer proceeds with a plain name
  await typeInto("#profile-name", "Alex");
  await sleep(200);
  await shot(`${tag}-02-name`);
  await clickByText("button", "Create local profile");
  rec.screens.push({ screen: "02-name", clicked: true });
  await waitFor(`!!document.body && document.body.innerText.includes('Choose a language pack')`);

  await shot(`${tag}-03-packs`);
  d = await dump(`${tag}-03-packs`);
  rec.screens.push({ screen: "03-packs", body: d.body.slice(0, 4000) });

  // (b) poke the dead Continue before any install
  await clickByText("button", "Continue");
  await sleep(250);
  await shot(`${tag}-03b-continue-poked`);

  // select RU and install
  await evaluate(`(() => {
    const rows = [...document.querySelectorAll('[name="pack"]')];
    const ru = rows.find((i) => (i.closest('label')?.textContent ?? '').includes('Russian'));
    if (!ru) throw new Error('no RU pack row');
    ru.click();
  })()`);
  await sleep(250);
  // Install on the RU row specifically (the bare nth Install button hits the
  // first row, which is JA — a harness trap that fakes a dead Continue).
  await evaluate(`(() => {
    const btn = [...document.querySelectorAll('button')].find((b) =>
      (b.textContent ?? '').trim() === 'Install' &&
      (b.closest('.radio-row')?.textContent ?? '').includes('Russian'));
    if (!btn) throw new Error('no RU-row Install button');
    btn.click();
  })()`);
  step("click RU-row Install");
  // The bundled install at HEAD fails validation (260 supply rows without
  // media manifest rows — the nightly's headline finding). Capture the error
  // state as shipped, then fall back to the published catalog pack so the
  // rest of the walk still measures the real app.
  let installed = await waitFor(
    `!!document.body && [...document.querySelectorAll('button')].some((x) => (x.textContent ?? '').trim() === 'Continue' && !x.disabled)`,
    15,
    1000,
  );
  if (!installed) {
    rec.bundledInstallDeadEnd = await evaluate(`(() => {
      const t = document.body.innerText;
      const m = /validation error|media manifest|cannot|failed|error/i.exec(t);
      return { errorShown: m ? t.slice(Math.max(0, m.index - 200), m.index + 500) : null };
    })()`);
    await shot(`${tag}-04-bundled-install-error`);
    await dump(`${tag}-04-bundled-install-error`);
    step("bundled install failed as shipped — falling back to catalog install");
    await evaluate(
      `window.__seed='pending'; fetch('/api/install_catalog_pack', { method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({ packId: ${JSON.stringify(PACK_ID)} }) }).then((r) => r.json()).then((j) => { window.__seed = j && j.error ? 'ERR:' + j.error : 'ok'; }).catch((e) => { window.__seed = 'ERR:' + e; }); "started"`,
    );
    installed = await waitFor(
      `(() => { const done = [...document.querySelectorAll('button')].some((x) => (x.textContent ?? '').trim() === 'Continue' && !x.disabled); const seed = window.__seed || 'pending'; return { done, seed }; })()`,
      900,
      1000,
    );
    step(`catalog install: ${JSON.stringify(installed)}`);
    installed = typeof installed === "object" ? installed.done : installed;
  }
  await shot(`${tag}-04-installed`);
  rec.installedToContinue = installed;
  await clickByText("button", "Continue");
  await waitFor(
    `!!document.body && document.body.innerText.includes('Speaking activities need a microphone')`,
  );
  await shot(`${tag}-05-mic`);
  d = await dump(`${tag}-05-mic`);
  rec.screens.push({ screen: "05-mic", body: d.body.slice(0, 2000) });
  await clickByText("button", "Skip for now");
  await waitFor(
    `!!document.body && document.body.innerText.includes('Speaking activities need a microphone')`,
    60,
    500,
  ).catch(() => {}); // optional: a fresh install already sits on the mic step
  await sleep(400);
  await clickByText("button", "Skip for now", { nth: 0 });
  const homeUp = await waitFor(
    `!!document.body && document.body.innerText.includes('Hi Alex')`,
    240,
    500,
  );
  rec.wizardFinished = homeUp;

  // home stable-healthy (HOME-FLASH pattern)
  const healthy = await waitFor(
    `!!document.body && (() => { const t=document.body.innerText; return !t.includes('No language is set') && document.querySelectorAll('[data-unit]').length > 0; })()`,
  );
  rec.homeHealthy = healthy;
  await sleep(900);
  await shot(`${tag}-06-home`);
  d = await dump(`${tag}-06-home`);
  rec.screens.push({ screen: "06-home", nav: d.buttons.filter((b) => b.text).slice(0, 60) });
  rec.homeClips = d.clips;
  rec.homeHscroll = d.hscroll;

  // (a) start the session from the frontier affordance
  const startedSession =
    (await clickByText("button", "Start")) ?? (await clickByText("a", "Start"));
  await sleep(1200);
  await shot(`${tag}-07-session-open`);
  d = await dump(`${tag}-07-session-open`);
  rec.screens.push({ screen: "07-session", started: startedSession, body: d.body.slice(0, 3000) });

  // drive up to 4 activities, screenshot every state change
  for (let i = 0; i < 6; i++) {
    const name = `08-${String(i + 1).padStart(2, "0")}-activity`;
    d = await dump(`${tag}-${name}`);
    await shot(`${tag}-${name}`);
    // encounter screen?
    if (d.buttons.some((b) => b.text.includes("Start practicing"))) {
      await clickByText("button", "Start practicing");
      await sleep(900);
      continue;
    }
    // grade a choice if the drill shows choices
    const clicked = await evaluate(`(() => {
      const c = [...document.querySelectorAll('button')].filter((b) => b.offsetParent && (b.closest('[aria-label="Choices"]') || b.className.includes?.('choice')) && !b.disabled);
      if (!c.length) return null;
      c[0].click();
      return (c[0].textContent ?? '').trim().slice(0, 80);
    })()`);
    await sleep(700);
    await shot(`${tag}-${name}-graded`);
    if (!clicked) {
      // maybe a continue / next affordance
      const went =
        (await clickByText("button", "Continue to next activity")) ??
        (await clickByText("button", "Continue")) ??
        (await clickByText("button", "Next"));
      if (!went) break;
      await sleep(900);
    }
  }

  // exit the session
  await shot(`${tag}-09-session-end`);
  d = await dump(`${tag}-09-session-end`);
  rec.screens.push({
    screen: "09-session-end",
    buttons: d.buttons.map((b) => ({ t: b.text.slice(0, 60), d: b.disabled })),
  });
  const exiter =
    (await clickByText("button", "Back to plan")) ??
    (await clickByText("button", "End session")) ??
    (await clickByText("button", "Finish")) ??
    (await clickByText("button", "Done"));
  rec.screens.push({ screen: "09-exit", exiter });
  await sleep(900);
  await shot(`${tag}-10-home-after`);

  // nav sweep: dump tab labels, click every nav tab
  d = await dump(`${tag}-11-nav`);
  const tabs = d.buttons.filter((b) =>
    /Words|Progress|Settings|Today|Practice|Read|Scenarios|Library/.test(b.text),
  );
  rec.nav = tabs.map((b) => ({ t: b.text, rect: b.rect }));
  let n = 12;
  for (const t of ["My Words", "Progress", "Settings"]) {
    const label = tabs.find((b) => b.text.includes(t))?.text ?? t;
    await clickByText("button", label).catch(() => {});
    await sleep(900);
    const nm = `${String(n).padStart(2, "0")}-${t.replace(/\s+/g, "").toLowerCase()}`;
    await shot(`${tag}-${nm}`);
    const dd = await dump(`${tag}-${nm}`);
    rec.screens.push({
      screen: nm,
      clips: dd.clips,
      hscroll: dd.hscroll,
      body: dd.body.slice(0, 5000),
    });
    n += 1;
  }

  // (b) abuse the My Words add form
  await clickByText("button", "My Words").catch(() => {});
  await sleep(700);
  await clickByText("button", "Add").catch(async () => {
    await clickByText("button", "Add a word").catch(() => {});
  });
  await sleep(500);
  await shot(`${tag}-15-add-form-open`);
  // (b) EMPTY-required dead-end probe (UX-ADDFORM-2026-11-29): press exactly
  // where the disabled submit sits and ask whether ANY explanation appears.
  const poke = await evaluate(`(() => {
    const btn = [...document.querySelectorAll('button')].find((x) => (x.textContent ?? '').trim() === 'Add to my words' && x.offsetParent);
    if (!btn) return { submitFound: false };
    const disabled = btn.disabled === true;
    btn.parentElement.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true }));
    btn.parentElement.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));
    return { submitFound: true, disabled };
  })()`);
  await sleep(350);
  await shot(`${tag}-15b-add-empty-poked`);
  const pokeDump = await dump(`${tag}-15b-add-empty-poked`);
  rec.emptyRequiredPoke = {
    ...poke,
    explanationVisible: /enter a word|required|type a word|add a word first/i.test(pokeDump.body),
  };
  // (b) abusive payload into EVERY visible text input — a first-timer types
  // into whatever looks inviting, not only the required one.
  const abuse = "   \n\t 🦊🦊🦊 " + "слово".repeat(90) + " \u0000 ‮ bidi ‬ x".repeat(30);
  const fieldProbe = await evaluate(`(() => {
    const els = [...document.querySelectorAll('input:not([type=radio]):not([type=checkbox]), textarea')].filter((e) => e.offsetParent);
    const out = [];
    for (const el of els) {
      const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, ${JSON.stringify(abuse)});
      el.dispatchEvent(new Event('input', { bubbles: true }));
      out.push({ id: el.id ?? null, maxLength: el.maxLength, len: el.value.length });
    }
    return out;
  })()`);
  await sleep(300);
  await shot(`${tag}-16-add-abused`);
  const afterSubmit = await evaluate(`(() => {
    const b = [...document.querySelectorAll('button')].filter((x) => x.offsetParent && /Save|Add/.test(x.textContent ?? '') && !x.disabled);
    if (!b.length) return 'no-enabled-submit';
    b[b.length - 1].click();
    return 'clicked';
  })()`);
  await sleep(900);
  await shot(`${tag}-17-add-after-submit`);
  const dd = await dump(`${tag}-17-add-after-submit`);
  rec.myWordsAbuse = {
    fieldProbe,
    afterSubmit,
    bodyTail: dd.body.slice(-1500),
    submitButtons: dd.buttons.filter((b) => /Add|Save/.test(b.text)),
  };
  // (a) happy path stays reachable after abuse: clear the junk, add a real word.
  const validAdd = await evaluate(`(() => {
    for (const el of document.querySelectorAll('#mine-surface,#mine-reading,#mine-gloss,#mine-source')) {
      if (!el) continue;
      const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, '');
      el.dispatchEvent(new Event('input', { bubbles: true }));
    }
    const el = document.querySelector('#mine-surface');
    if (!el) return { surface: false };
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, 'кофе');
    el.dispatchEvent(new Event('input', { bubbles: true }));
    const btn = [...document.querySelectorAll('button')].find((x) => (x.textContent ?? '').trim() === 'Add to my words');
    if (!btn || btn.disabled) return { surface: true, enabled: btn ? btn.disabled === false : false };
    btn.click();
    return { surface: true, enabled: true, clicked: true };
  })()`);
  await sleep(900);
  await shot(`${tag}-18-add-valid`);
  const validDump = await dump(`${tag}-18-add-valid`);
  rec.validAdd = { ...validAdd, landedInList: /кофе/.test(validDump.body) };

  // Settings bottom (capture beyond viewport for presence claims)
  await clickByText("button", "Settings").catch(() => {});
  await sleep(700);
  await shot(`${tag}-18-settings-full`, { beyond: true });

  writeFileSync(join(OUT, `audit-${tag}.json`), JSON.stringify(rec, null, 1));
  step(`pass ${tag} done`);
  if (pageTargetId) {
    await send("Target.closeTarget", { targetId: pageTargetId }, null).catch(() => {});
    pageTargetId = null;
  }
  return rec;
}

try {
  await startChrome();
  for (const vp of VIEWPORTS) {
    try {
      report.viewports.push(await pass(vp));
    } catch (e) {
      step(`pass ${vp.tag} FAILED: ${e.message}`);
      report.viewports.push({ tag: vp.tag, error: String(e).slice(0, 4000) });
    }
  }
} finally {
  writeFileSync(join(OUT, `audit-driver.log`), log.join("\n") + "\n");
  writeFileSync(join(OUT, `audit-report.json`), JSON.stringify(report, null, 1));
  chrome?.kill("SIGTERM");
  serve?.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 800));
  if (chromeDir)
    rmSync(chromeDir, { recursive: true, force: true, maxRetries: 8, retryDelay: 300 });
}
console.log("AUDIT DONE");
