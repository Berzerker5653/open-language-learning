#!/usr/bin/env node
/**
 * MYWORDS-ADD-COMPACT-001 visual-inspection capture (dev-only evidence tooling).
 * Proves the My Words manual add form ships CLOSED behind an "Add a word"
 * disclosure at 390x844: while the list is empty the story's own action is
 * the only opener, pressing it reveals and focuses the four inputs, the old
 * dead #mine-surface anchor is gone, and once a word exists the standalone
 * toggle (aria-expanded) takes over — one "Add a word" control at a time.
 * Same plumbing as settings-collapse-capture.mjs (lts-serve + CDP mobile).
 *
 *   usage: SERVE_BIN=<path> SERVE_DIST=<dist dir> OUT_DIR=<dir> \
 *          node scripts/mywords-add-compact-capture.mjs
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
const OUT = resolve(process.env.OUT_DIR ?? join(REPO, "state/evidence/MYWORDS-ADD-COMPACT-001"));
mkdirSync(OUT, { recursive: true });
const PACK_ID = "org.openlanguage.ru-ru.reference";
const PROFILE = "MyWords Add Capture";
const PORT = 18340 + (process.pid % 60);
const BASE = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const result = { out: OUT, checks: [], failures: 0, errors: [] };
const check = (name, pass, measured) => {
  result.checks.push({ name, pass, measured });
  if (!pass) result.failures++;
  console.log(`${pass ? "PASS" : "FAIL"} ${name} — ${JSON.stringify(measured)}`);
};

const dataDir = mkdtempSync(join(tmpdir(), "lts-mac001-data-"));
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

const clickByText = (text) =>
  evaluate(`(() => {
    const el = [...document.querySelectorAll('button')].find((b) =>
      (b.textContent ?? '').trim() === ${JSON.stringify(text)} ||
      (b.textContent ?? '').includes(${JSON.stringify(text)}));
    if (!el) return false;
    el.scrollIntoView({ block: 'center' });
    el.click();
    return true;
  })()`);

const addWordButtons = () =>
  evaluate(
    `[...document.querySelectorAll('button')].filter((b) => (b.textContent ?? '').trim() === 'Add a word').length`,
  );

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

  chromeDir = mkdtempSync(join(tmpdir(), "lts-mac001-chrome-"));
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
  await send("Page.navigate", { url: `${BASE}/?v=mac001` });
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

  if (!(await clickByText("My Words"))) throw new Error("nav: My Words tab never appeared");
  for (let i = 0; i < 80; i++) {
    if (await evaluate(`document.body.innerText.includes('Nothing mined yet.')`)) break;
    await sleep(250);
  }

  // --- fold 1: empty list, form CLOSED behind the story's action ------------
  const closedEmpty = await evaluate(`(() => {
    const form = document.querySelector('#mine-add-form');
    const shown = (el) => {
      if (!el) return false;
      const cs = getComputedStyle(el);
      return cs.display !== 'none' && cs.visibility !== 'hidden';
    };
    const story = document.querySelector('[data-testid="mywords-empty"]');
    const storyRect = story ? story.getBoundingClientRect() : null;
    return {
      formHidden: !!form && form.hasAttribute('hidden') && !shown(form),
      toggle: !!document.querySelector('.add-word-toggle'),
      anchors: document.querySelectorAll('a[href="#mine-surface"]').length,
      storyVisible: !!story && shown(story),
      storyOnFold: !!storyRect && storyRect.top >= 0 && storyRect.bottom <= 844,
      noHScroll: document.documentElement.scrollWidth <= 390,
    };
  })()`);
  check("empty: add form ships hidden", closedEmpty.formHidden, closedEmpty.formHidden);
  check(
    "empty: no duplicate toggle while the story carries the action",
    closedEmpty.toggle === false,
    closedEmpty.toggle,
  );
  check("empty: dead #mine-surface anchor removed", closedEmpty.anchors === 0, closedEmpty.anchors);
  check(
    "empty: the single Add a word control is the story action",
    (await addWordButtons()) === 1,
    await addWordButtons(),
  );
  check("empty: story + action resolve on the first fold", closedEmpty.storyOnFold, closedEmpty);
  check("empty: no horizontal overflow at 390px", closedEmpty.noHScroll, closedEmpty.noHScroll);
  await shot("mywords-empty-closed");

  // --- press the story action: the form opens and takes focus ---------------
  if (!(await clickByText("Add a word"))) throw new Error("empty-state action not clickable");
  await sleep(400);
  const opened = await evaluate(`(() => {
    const form = document.querySelector('#mine-add-form');
    const inputs = ['mine-surface', 'mine-reading', 'mine-gloss', 'mine-source'].map((id) => {
      const el = document.querySelector('#' + id);
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && r.bottom <= 844;
    });
    return {
      formShown: !!form && !form.hasAttribute('hidden'),
      fourInputsOnFold: inputs.every(Boolean),
      focused: document.activeElement ? document.activeElement.id : null,
      addBtn: [...document.querySelectorAll('button')].some((b) =>
        (b.textContent ?? '').includes('Add to my words')),
    };
  })()`);
  check("press: the disclosure opens the form", opened.formShown, opened.formShown);
  check("press: all four inputs render on the fold", opened.fourInputsOnFold, opened);
  check(
    "press: the cursor lands in the surface field",
    opened.focused === "mine-surface",
    opened.focused,
  );
  check("press: the Add-to-my-words submit is visible", opened.addBtn, opened.addBtn);
  await shot("mywords-empty-open");

  // --- add one word through the form; the standalone toggle takes over ------
  await evaluate(`(() => {
    const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
    const fill = (id, v) => {
      const el = document.querySelector('#' + id);
      set.call(el, v);
      el.dispatchEvent(new Event('input', { bubbles: true }));
    };
    fill('mine-surface', 'кошка');
    fill('mine-gloss', 'cat');
    fill('mine-source', 'capture session');
  })()`);
  await sleep(300);
  if (!(await clickByText("Add to my words"))) throw new Error("Add to my words not clickable");
  for (let i = 0; i < 80; i++) {
    if (await evaluate(`!!document.querySelector('.mine-card')`)) break;
    await sleep(250);
  }
  const closedWords = await evaluate(`(() => {
    const form = document.querySelector('#mine-add-form');
    const t = document.querySelector('.add-word-toggle');
    return {
      card: !!document.querySelector('.mine-card'),
      surfaceInList: (document.querySelector('.mine-card .w')?.textContent ?? '').includes('кошка'),
      toggle: !!t,
      expanded: t ? t.getAttribute('aria-expanded') : null,
      formShown: !!form && !form.hasAttribute('hidden'),
      draftCleared: (document.querySelector('#mine-surface')?.value ?? null) === '',
    };
  })()`);
  check("added: the word row rendered", closedWords.card && closedWords.surfaceInList, closedWords);
  check(
    "added: the standalone toggle owns the disclosure; form stays open for a back-to-back add with a cleared draft",
    closedWords.toggle &&
      closedWords.expanded === "true" &&
      closedWords.formShown &&
      closedWords.draftCleared,
    closedWords,
  );
  check(
    "added: still exactly one Add a word control",
    (await addWordButtons()) === 1,
    await addWordButtons(),
  );
  await shot("mywords-words-open");

  if (!(await clickByText("Add a word"))) throw new Error("toggle not clickable");
  await sleep(400);
  const reopened = await evaluate(`(() => {
    const form = document.querySelector('#mine-add-form');
    const t = document.querySelector('.add-word-toggle');
    return { expanded: t ? t.getAttribute('aria-expanded') : null, hidden: !!form && form.hasAttribute('hidden') };
  })()`);
  check(
    "toggle: a press collapses the form again (aria-expanded=false)",
    reopened.hidden && reopened.expanded === "false",
    reopened,
  );
  await shot("mywords-words-closed");

  result.errors = result.errors ?? [];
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
