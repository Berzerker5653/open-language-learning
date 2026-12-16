#!/usr/bin/env node
// t_6a7a05c3 attribution probe v2. Fixes v1's unitRefs bug (now extracts
// content_refs blocks only, like the harnesses). Adds: DOM element locator
// for the 'Russian Reference Pack' string, full innerText dumps to files,
// drill-diag with the OLD matcher on catalog 0.5.6, and scene variants with
// the FIXED matcher on repo 0.5.7 (scene1: 1 done + 1 partial; scene2:
// 2 done + stress-review partial) measuring offer/pin/chip/above-pin.
import { spawn } from "node:child_process";
import {
  writeFileSync, readFileSync, mkdtempSync, existsSync, rmSync, readdirSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const SERVE_BIN = resolve(process.env.SERVE_BIN ?? "");
const SERVE_DIST = resolve(process.env.SERVE_DIST ?? "");
const OUT = resolve(process.env.OUT ?? "/home/hunter/.hermes/cache/scratch/t6a7a05c3");
if (!existsSync(SERVE_BIN) || !existsSync(SERVE_DIST)) { console.error("env"); process.exit(2); }
const REPO = "/home/hunter/game-dev/LTS";
const PACK_ID = "org.openlanguage.ru-ru.reference";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const NL = String.fromCharCode(10);

function orthoMap() {
  const m = new Map();
  const d = join(REPO, "languages/ru-RU/orthography");
  for (const f of readdirSync(d).filter((x) => x.endsWith(".jsonl"))) {
    for (const line of readFileSync(join(d, f), "utf8").split(NL)) {
      if (!line.trim()) continue;
      try { const e = JSON.parse(line); if (e?.id) m.set(e.id, { symbol: e.symbol, reading: e.reading, sound: e.sound }); } catch {}
    }
  }
  return m;
}
function unitRefsOf(dataDir) {
  const packsRoot = join(dataDir, "packs", PACK_ID);
  const version = readdirSync(packsRoot)[0];
  const unitsDir = join(packsRoot, version, "curriculum", "units");
  const unitRefs = new Map();
  for (const f of readdirSync(unitsDir).filter((x) => x.endsWith(".yaml"))) {
    const text = readFileSync(join(unitsDir, f), "utf8");
    let id = null;
    for (const line of text.split(NL)) {
      if (line.startsWith('id: "')) { id = line.slice(5, -1); break; }
    }
    const actStart = text.indexOf("activities:");
    const actEnd = text.indexOf("generation_contract:");
    if (!id || actStart < 0 || actEnd <= actStart) continue;
    const act = text.slice(actStart, actEnd);
    const refs = [];
    let at = 0;
    while (true) {
      const i = act.indexOf("content_refs:", at);
      if (i < 0) break;
      const b = act.indexOf("[", i);
      const e = act.indexOf("]", b);
      if (b < 0 || e < 0) break;
      const block = act.slice(b, e);
      for (const mm of block.matchAll(/"(ru\.[a-z0-9._-]+)"/g)) refs.push(mm[1]);
      at = e + 1;
    }
    unitRefs.set(id, refs);
  }
  return { unitRefs, version };
}

async function startServe(port, dataDir) {
  const BASE = `http://127.0.0.1:${port}`;
  const serve = spawn(SERVE_BIN, [`127.0.0.1:${port}`], {
    env: { ...process.env, LTS_DATA_DIR: dataDir, LTS_SERVE_DIST: SERVE_DIST },
    stdio: ["ignore", "pipe", "pipe"],
  });
  let log = "";
  serve.stdout.on("data", (c) => (log += c));
  serve.stderr.on("data", (c) => (log += c));
  for (let i = 0; i < 80; i++) {
    try { const r = await fetch(`${BASE}/api/capabilities`); if (r.ok) break; } catch {}
    await sleep(250);
  }
  return { serve, BASE, getLog: () => log };
}
async function mkApi(BASE) {
  return async function api(command, body) {
    const r = await fetch(`${BASE}/api/${command}`, {
      method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body ?? {}),
    });
    return { status: r.status, value: await r.json().catch(() => null) };
  };
}
function makeDrill(api, profileId, orthById, acceptSound) {
  return async function drill(ref) {
    for (let attempt = 0; attempt < 4; attempt++) {
      const task = await api("practice_task", { profileId, contentId: ref, modality: "orthography-recognition", revealReading: false });
      if (task.status !== 200) continue;
      const t = task.value?.task ?? task.value ?? {};
      if (!Array.isArray(t.choices)) continue;
      const meta = orthById.get(ref);
      const cands = acceptSound ? [meta.reading, meta.symbol, meta.sound] : [meta.reading, meta.symbol];
      const idx = cands.map((want) => t.choices.findIndex((c) => c === want)).find((i) => i >= 0);
      if (idx < 0) return { ok: false, diag: { ref, choices: t.choices, meta } };
      const g = await api("practice_submit", {
        profileId, contentId: ref, modality: "orthography-recognition", choiceIndex: idx,
        answer: null, revealReading: false, sessionId: null, stageId: null,
      });
      if (g.status === 200 && g.value?.correct) return { ok: true };
    }
    return { ok: false, diag: { ref, e: "no usable task" } };
  };
}
async function openChrome(BASE, profileName, tag) {
  const profileDir = mkdtempSync(join(tmpdir(), "lts-probe2-chrome-"));
  const chrome = spawn(process.env.CHROME ?? "google-chrome-stable",
    ["--headless=new", "--no-sandbox", "--disable-gpu", "--remote-debugging-port=0",
      `--user-data-dir=${profileDir}`, "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"],
    { stdio: ["ignore", "pipe", "pipe"] });
  let wsUrl = null;
  chrome.stderr.on("data", (chunk) => {
    const s = chunk.toString();
    const at = s.indexOf("DevTools listening on ws://");
    if (at >= 0 && !wsUrl) wsUrl = s.slice(at + "DevTools listening on ".length).split(NL)[0].trim();
  });
  for (let i = 0; !wsUrl && i < 100; i++) await sleep(100);
  const ws = new WebSocket(wsUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  let nextId = 1;
  const pending = new Map();
  ws.addEventListener("message", (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  });
  function send(method, params = {}, sessionId) {
    const id = nextId++;
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    return new Promise((res, rej) => pending.set(id, (m) => (m.error ? rej(new Error(method + ": " + m.error.message)) : res(m.result))));
  }
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId);
  async function evaluate(expression) {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId);
    if (r.exceptionDetails) throw new Error("page eval: " + (r.exceptionDetails.exception?.description ?? "error"));
    return r.result.value;
  }
  await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 1, mobile: true }, sessionId);
  async function resume() {
    await send("Page.navigate", { url: `${BASE}/?v=${tag}-${Date.now()}` }, sessionId);
    for (let i = 0; i < 60; i++) {
      await sleep(250);
      const ok = await evaluate(`(() => {
        const el = [...document.querySelectorAll('button')]
          .filter((b) => (b.textContent ?? '').includes('Continue'))
          .find((b) => { let n = b; for (let i = 0; i < 6 && n; i++) { n = n.parentElement; if (n && (n.textContent ?? '').includes(${JSON.stringify(profileName)})) return true; } return false; });
        if (!el) return false; el.click(); return true;
      })()`);
      if (ok) return true;
    }
    return false;
  }
  return { chrome, chromeDir: profileDir, evaluate, resume, sessionId };
}

const PACK_STR = "Russian Reference Pack";
const ELEMENT_PROBE = `(() => {
  const want = ${JSON.stringify(PACK_STR)};
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    if ((n.textContent ?? '').includes(want)) {
      const el = n.parentElement;
      out.push({
        tag: el?.tagName, cls: el?.className, text: (n.textContent ?? '').slice(0, 120),
        path: (() => { let p = []; let q = el; for (let i = 0; q && i < 6; i++) { p.unshift(q.tagName.toLowerCase() + (q.className && typeof q.className === 'string' ? '.' + q.className.split(' ').slice(0,2).join('.') : '')); q = q.parentElement; } return p.join(' > '); })(),
      });
    }
  }
  return out;
})()`;
const DOM_SNAPSHOT = `(() => {
  const unitOf = (el) => el.closest('[data-unit]')?.getAttribute('data-unit') ?? '?';
  const inVp = (b) => b.bottom > 0 && b.top < 844;
  const pins = [...document.querySelectorAll('.path-node-pin')];
  const pinNode = pins[0]?.closest('[data-unit]') ?? null;
  const pinRect = pinNode?.getBoundingClientRect() ?? null;
  const nodes = [...document.querySelectorAll('.path-node')];
  const pinIndex = nodes.findIndex((li) => li === pinNode);
  const above = pinIndex > 0 ? nodes.slice(0, pinIndex) : [];
  const chip = document.querySelector('[data-testid="path-next-up"]');
  return {
    packStr: document.body.innerText.includes(${JSON.stringify(PACK_STR)}),
    units: document.querySelectorAll('[data-unit]').length,
    pinCount: pins.length,
    pinUnit: pins[0] ? unitOf(pins[0]) : null,
    pinTop: pinRect ? Math.round(pinRect.top) : null,
    pinInView: pinRect ? inVp(pinRect) : false,
    nodesAbovePin: above.length,
    visibleAbove: above.filter((li) => inVp(li.getBoundingClientRect())).length,
    aboveDone: above.filter((li) => li.getAttribute('data-state') === 'done').length,
    chipPresent: Boolean(chip),
    chipText: chip?.textContent?.trim() ?? null,
  };
})()`;
function summarize(nodes) {
  return nodes.filter((n) => !n.locked)
    .map((n) => `${n.unit_id.split(".").pop()} done=${n.done} ip=${n.in_progress} refs=${n.refs_done}/${n.refs_total} cur=${n.current}`);
}

async function phaseA() {
  console.log("### PHASE A2 (catalog 0.5.6, OLD matcher, drill-diag + pack-string element probe)");
  const dataDir = mkdtempSync(join(tmpdir(), "lts-probe2A-data-"));
  const { serve, BASE, getLog } = await startServe(17863, dataDir);
  const api = await mkApi(BASE);
  await api("catalog_packs", {});
  const imp = await api("install_catalog_pack", { packId: PACK_ID });
  console.log("install_catalog_pack:", imp.status, imp.value?.installed?.version ?? JSON.stringify(imp.value)?.slice(0, 120));
  const profileId = (await api("create_profile", { displayName: "Probe Visual 2" })).value?.id;
  await api("switch_pack", { profileId, packId: PACK_ID });
  const orthById = orthoMap();
  const { unitRefs, version } = unitRefsOf(dataDir);
  console.log("pack version:", version, "parsed units:", unitRefs.size);
  const targets = ((await api("unit_path", { profileId })).value ?? [])
    .filter((n) => !n.locked && !n.done).map((n) => n.unit_id)
    .filter((u) => { const r = unitRefs.get(u) ?? []; return r.length >= 2 && r.every((x) => orthById.has(x)); })
    .slice(0, 2);
  console.log("targets:", targets);
  const drill = makeDrill(api, profileId, orthById, false);
  const fails = [];
  for (const r of [...new Set(unitRefs.get(targets[0]) ?? [])]) { const res = await drill(r); if (!res.ok) fails.push({ unit: targets[0], ...res.diag }); }
  for (const r of [...new Set(unitRefs.get(targets[1]) ?? [])].slice(0, -1)) { const res = await drill(r); if (!res.ok) fails.push({ unit: targets[1], ...res.diag }); }
  console.log("OLD-matcher drill failures:", JSON.stringify(fails, null, 1));
  console.log("unit_path:", summarize((await api("unit_path", { profileId })).value ?? []).join(" | "));
  const br = await openChrome(BASE, "Probe Visual 2", "a2");
  const okResume = await br.resume();
  console.log("resumed:", okResume);
  await sleep(2500);
  console.log("elements with pack string:", JSON.stringify(await br.evaluate(ELEMENT_PROBE), null, 1));
  const dom = await br.evaluate(DOM_SNAPSHOT);
  console.log("DOM:", JSON.stringify(dom));
  const fullText = await br.evaluate("document.body.innerText");
  writeFileSync(join(OUT, "innerText-catalog056.txt"), fullText);
  console.log("innerText len:", fullText.length);
  console.log("serveLog:", JSON.stringify(getLog().slice(-300)));
  br.chrome.kill(); serve.kill();
  await sleep(400);
  rmSync(br.chromeDir, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 });
}

async function phaseB() {
  console.log("### PHASE B2 (repo 0.5.7, FIXED matcher; scene1 then scene2)");
  const dataDir = mkdtempSync(join(tmpdir(), "lts-probe2B-data-"));
  const { serve, BASE } = await startServe(17864, dataDir);
  const api = await mkApi(BASE);
  await api("install_pack", { packId: PACK_ID });
  const profileId = (await api("create_profile", { displayName: "Probe Pin 2" })).value?.id;
  await api("switch_pack", { profileId, packId: PACK_ID });
  const orthById = orthoMap();
  const { unitRefs, version } = unitRefsOf(dataDir);
  console.log("pack version:", version, "parsed units:", unitRefs.size);
  const targets = ((await api("unit_path", { profileId })).value ?? [])
    .filter((n) => !n.locked && !n.done).map((n) => n.unit_id)
    .filter((u) => { const r = unitRefs.get(u) ?? []; return r.length >= 2 && r.every((x) => orthById.has(x)); })
    .slice(0, 2);
  console.log("targets:", targets);
  const drill = makeDrill(api, profileId, orthById, true);
  const uniq = (xs) => [...new Set(xs)];

  async function drive(unitId, refs) {
    const fails = [];
    for (let round = 0; round < 4; round++) {
      const pend = refs.slice();
      for (const r of pend) { const res = await drill(r); if (!res.ok) fails.push(res.diag); }
      const node = ((await api("unit_path", { profileId })).value ?? []).find((n) => n.unit_id === unitId);
      console.log(`drive ${unitId} round ${round}: refs=${node?.refs_done}/${node?.refs_total} done=${node?.done} fails=${fails.length}`);
      if (node?.done || (node?.refs_done ?? 0) >= refs.length) break;
    }
    if (fails.length) console.log("fixed-matcher failures:", JSON.stringify(fails.slice(0, 3)));
  }

  // scene 1: unit0 DONE, unit1 refs-minus-last (honest partial)
  await drive(targets[0], uniq(unitRefs.get(targets[0])));
  await drive(targets[1], uniq(unitRefs.get(targets[1])).slice(0, -1));
  const nodes1 = (await api("unit_path", { profileId })).value ?? [];
  console.log("SCENE1 unit_path:", summarize(nodes1).join(" | "));
  console.log("SCENE1 offer:", JSON.stringify((await api("current_offer", { profileId })).value));
  const br = await openChrome(BASE, "Probe Pin 2", "b2");
  console.log("SCENE1 resumed:", await br.resume());
  await sleep(2500);
  console.log("SCENE1 DOM:", JSON.stringify(await br.evaluate(DOM_SNAPSHOT)));
  writeFileSync(join(OUT, "innerText-repo057-scene1.txt"), await br.evaluate("document.body.innerText"));

  // scene 2: unit1 DONE too + stress-review partial (first ref only)
  await drive(targets[1], uniq(unitRefs.get(targets[1])));
  const stress = "ru.unit.on-ramp.cyrillic-stress-review";
  const srRefs = uniq(unitRefs.get(stress) ?? []);
  for (const r of srRefs.slice(0, 1)) { const res = await drill(r); console.log("stress first-ref drill:", r, res.ok); }
  const nodes2 = (await api("unit_path", { profileId })).value ?? [];
  console.log("SCENE2 unit_path:", summarize(nodes2).join(" | "));
  console.log("SCENE2 offer:", JSON.stringify((await api("current_offer", { profileId })).value));
  console.log("SCENE2 resumed:", await br.resume());
  await sleep(2500);
  console.log("SCENE2 DOM:", JSON.stringify(await br.evaluate(DOM_SNAPSHOT)));
  br.chrome.kill(); serve.kill();
  await sleep(400);
  rmSync(br.chromeDir, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 });
}

try { await phaseA(); } catch (e) { console.error("PHASE A2 FAILED:", e?.message ?? e); }
console.log("=".repeat(70));
try { await phaseB(); } catch (e) { console.error("PHASE B2 FAILED:", e?.message ?? e); }
process.exit(0);
