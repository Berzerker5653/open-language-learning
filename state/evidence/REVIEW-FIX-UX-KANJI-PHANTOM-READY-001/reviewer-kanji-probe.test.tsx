// REVIEW-FIX-UX-KANJI-PHANTOM-READY-001 reviewer probe (scratch artifact, NEVER committed).
// Methods DIFFERENT from the lane's full-App journey probes:
//   P1 SYMBOLIC   - extract the shipped hub predicate/default from the .tsx BYTES and
//                   evaluate it over the whole flag domain with no rendering.
//   P2 EXECUTED SOURCE - extract the shipped probe-effect BODY text out of App.tsx and
//                   EXECUTE it against stubbed invoke answers; measure the flag trajectory.
//   P3 DIRECT RENDER - renderToStaticMarkup of the real shipped PracticeHub with those
//                   measured values plus the component-default render (no prop passed).
//   P4 DIRECT CALL   - exercise the shipped packRequest guard directly with an invoke spy
//                   (no rendering) for the falsified-422 half.
//   P5 BADGE CENSUS  - count graded/formative badges on the three real renders.
// Driven by PROBE_EXPECT=base|tip so the SAME file hard-asserts both directions.
import { readFileSync, appendFileSync, existsSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { HUB_MODES, PracticeHub } from "./hub";
import { packRequest } from "./app/primitives";

const NL = String.fromCharCode(10);
const MODE = process.env.PROBE_EXPECT ?? "none";
const OUT = process.env.PROBE_OUT;
const SRC = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8");

function logline(s: string): void {
  process.stdout.write(s + NL);
  if (OUT) appendFileSync(OUT, s + NL);
}

// ---- byte-level extraction helpers (no regex; indexOf/brace-scan only) ----
function between(hay: string, startMarker: string, openCh: string, closeCh: string): string {
  const at = hay.indexOf(startMarker);
  if (at < 0) throw new Error("marker missing: " + startMarker);
  let i = hay.indexOf(openCh, at);
  let depth = 0;
  for (let j = i; j < hay.length; j++) {
    if (hay[j] === openCh) depth++;
    else if (hay[j] === closeCh) {
      depth--;
      if (depth === 0) return hay.slice(i + 1, j);
    }
  }
  throw new Error("unbalanced from: " + startMarker);
}

function extractHubDefault(hub: string): string {
  const at = hub.indexOf("export function PracticeHub(");
  const seg = hub.slice(at, hub.indexOf("{", at) + 4000);
  const k = seg.indexOf("kanjiAvailable =");
  if (k < 0) throw new Error("hub prop default missing");
  return seg.slice(k + "kanjiAvailable =".length, seg.indexOf(",", k)).trim();
}

function extractHubFilterBody(hub: string): string {
  const marker = "HUB_MODES.filter((m) => ";
  const at = hub.indexOf(marker);
  if (at < 0) throw new Error("hub filter missing");
  const rest = hub.slice(at + marker.length);
  const end = rest.indexOf(");" + NL);
  return rest.slice(0, end).trim();
}

function extractInitialState(app: string): { raw: string; value: unknown } {
  const at = app.indexOf("const [kanjiAvailable, setKanjiAvailable] = useState");
  if (at < 0) throw new Error("App kanjiAvailable state missing");
  let i = app.indexOf("useState", at) + "useState".length;
  if (app.slice(i, i + 1) === "<") {
    // skip a generics group with a depth scan, then take the call parens
    let depth = 0;
    for (; i < app.length; i++) {
      if (app[i] === "<") depth++;
      else if (app[i] === ">") {
        depth--;
        if (depth === 0) {
          i++;
          break;
        }
      }
    }
  }
  while (app[i] !== "(") i++;
  const raw = between(app.slice(i), "(", "(", ")");
  return { raw, value: new Function("return (" + raw + ")")() };
}

function extractProbeEffectBody(app: string): string {
  const anchor = app.indexOf("// I03: ask the engine whether this profile");
  if (anchor < 0) throw new Error("probe effect anchor missing");
  const arrow = app.indexOf("useEffect(() => {", anchor);
  return between(app.slice(arrow), "useEffect(() => {", "{", "}");
}

function runEffect(body: string, init: unknown, arm: string): { inflight: unknown; read: () => unknown } {
  let value: unknown = init;
  const set = (v: unknown) => {
    value = typeof v === "function" ? (v as (p: unknown) => unknown)(value) : v;
  };
  const inv = (cmd: string): Promise<unknown> => {
    if (cmd !== "kanji_available") return Promise.resolve(null);
    if (arm === "never") return new Promise<unknown>(() => undefined);
    if (arm === "reject") return Promise.reject(new Error("pack not installed"));
    return Promise.resolve(arm === "yes");
  };
  const fn = new Function("inv", "profileId", "setKanjiAvailable", body);
  fn(inv, "p1", set);
  const inflight = value;
  return { inflight, read: () => value };
}

async function runEffectSettled(body: string, init: unknown, arm: string): Promise<unknown> {
  const r = runEffect(body, init, arm);
  for (let i = 0; i < 8; i++) await Promise.resolve();
  await new Promise((res) => setTimeout(res, 5));
  return r.read();
}

const APP = SRC("./App.tsx");
const HUB = SRC("./hub.tsx");
const hubDefault = extractHubDefault(HUB);
const filterBody = extractHubFilterBody(HUB);
const predicate = new Function("m", "kanjiAvailable", "return (" + filterBody + ")") as (
  m: { id: string },
  k: unknown,
) => boolean;
const offered = (k: unknown): boolean => predicate({ id: "kanji" }, k);
const state0 = extractInitialState(APP);
const effectBody = extractProbeEffectBody(APP);

const stripTags = (html: string) => html.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
const kanjiRendered = (html: string) => html.includes(">Kanji<");
const badges = (html: string) => html.match(/data-grade-kind="(graded|formative)"/g)?.length ?? 0;

const ARMS = ["never", "yes", "no", "reject"] as const;

describe("REVIEW-FIX-UX-KANJI-PHANTOM-READY-001 reviewer probe (mode " + MODE + ")", () => {
  it("P1+P2 symbolic predicate and executed source effect, over the whole domain", async () => {
    logline("=== PROBE mode=" + MODE + " HUB_MODES.length=" + HUB_MODES.length);
    logline("P1 hub prop default token (from bytes): " + hubDefault);
    logline("P1 hub filter predicate body (from bytes): " + filterBody);
    const hubDefaultRaw = hubDefault;
    const hubDefaultValue = new Function("return (" + hubDefaultRaw + ")")();
    for (const v of [undefined, null, false, true]) {
      // The component contract: an UNDEFINED prop is replaced by the destructuring
      // default, so what the filter actually sees is `effective`.
      const effective = v === undefined ? hubDefaultValue : v;
      // String() first would poison the truthiness column (String(null) === "null"
      // is a truthy string) - keep the raw value and booleanise it directly.
      const ret = predicate({ id: "kanji" }, effective);
      logline(
        "P1 prop=" + String(v) + " -> effective=" + String(effective) +
          " predicate returns=" + String(ret) + " -> OFFERED=" + String(Boolean(ret)),
      );
    }
    logline("P2 App useState initializer raw=" + state0.raw + " value=" + String(state0.value));
    logline("P2 executed effect body verbatim:" + NL + effectBody);
    const rows: Record<string, { inflight: unknown; settled: unknown }> = {};
    for (const arm of ARMS) {
      const inflight = runEffect(effectBody, state0.value, arm).inflight;
      const settled = await runEffectSettled(effectBody, state0.value, arm);
      rows[arm] = { inflight, settled };
      logline(
        "P2 arm=" + arm +
          " initial=" + String(state0.value) +
          " in-flight=" + String(inflight) +
          " settled=" + String(settled) +
          " | offered in-flight=" + String(offered(inflight)) +
          " offered settled=" + String(offered(settled)),
      );
    }
    if (MODE === "base") {
      // Component contract at base: the default IS an offer.
      expect(hubDefaultValue).toBe(true);
      expect(offered(hubDefaultValue)).toBe(true);
      // The defect as it stands at d95c618f: the pre-effect value and every
      // in-flight value are an OFFER, and a REFUSED read still offers forever.
      expect(offered(state0.value)).toBe(true);
      for (const arm of ARMS) expect(offered(rows[arm].inflight)).toBe(true);
      expect(String(rows.reject.settled)).toBe("true");
      expect(offered(rows.reject.settled)).toBe(true);
      expect(offered(rows.never.settled)).toBe(true);
      // and a real engine NO is the only arm that withholds
      expect(offered(rows.no.settled)).toBe(false);
    } else if (MODE === "tip") {
      expect(offered(state0.value)).toBe(false);
      for (const arm of ARMS) {
        expect(String(rows[arm].inflight)).toBe("null");
        expect(offered(rows[arm].inflight)).toBe(false);
      }
      expect(String(rows.reject.settled)).toBe("false");
      expect(offered(rows.reject.settled)).toBe(false);
      expect(String(rows.never.settled)).toBe("null");
      expect(offered(rows.never.settled)).toBe(false);
      expect(offered(rows.yes.settled)).toBe(true);
      expect(offered(rows.no.settled)).toBe(false);
    } else {
      throw new Error("PROBE_EXPECT unset - refusing to assert nothing");
    }
  });

  it("P3 direct render of the shipped PracticeHub with the measured values", () => {
    const asComponent = (k: unknown) =>
      renderToStaticMarkup(<PracticeHub onOpen={() => undefined} kanjiAvailable={k as never} />);
    const def = renderToStaticMarkup(<PracticeHub onOpen={() => undefined} />);
    const html: Record<string, string> = {
      default: def,
      undefined: asComponent(undefined),
      null: asComponent(null),
      false: asComponent(false),
      true: asComponent(true),
    };
    for (const [k, h] of Object.entries(html)) {
      logline("P3 render kanjiAvailable=" + k + " kanjiCard=" + String(kanjiRendered(h)) +
        " badges=" + badges(h) + " cardsOffered=" + HUB_MODES.filter((m) => h.includes(">" + m.label + "<")).length +
        " modes=" + HUB_MODES.length);
    }
    logline("P3 tag-stripped learner text (component default): " + stripTags(def).slice(0, 220));
    if (MODE === "base") {
      expect(kanjiRendered(def)).toBe(true);
      expect(kanjiRendered(html.undefined)).toBe(true);
      expect(kanjiRendered(html.null)).toBe(false); // base: null was already falsy; the phantom was the DEFAULT/optimistic true
      expect(kanjiRendered(html.false)).toBe(false);
      expect(kanjiRendered(html.true)).toBe(true);
      expect(badges(def)).toBe(HUB_MODES.length);
    } else if (MODE === "tip") {
      expect(kanjiRendered(def)).toBe(false);
      expect(kanjiRendered(html.undefined)).toBe(false);
      expect(kanjiRendered(html.null)).toBe(false);
      expect(kanjiRendered(html.false)).toBe(false);
      expect(kanjiRendered(html.true)).toBe(true);
      // the withheld card is the ONLY difference: nine badged cards remain
      expect(badges(html.true)).toBe(HUB_MODES.length);
      expect(badges(def)).toBe(HUB_MODES.length - 1);
      expect(badges(html.null)).toBe(HUB_MODES.length - 1);
    }
  });

  it("P4 the shipped packRequest guard, exercised directly (no rendering)", async () => {
    const calls: string[] = [];
    const inv = ((cmd: string, args: Record<string, unknown>) => {
      calls.push(cmd + ":" + JSON.stringify(args));
      return Promise.reject(new Error("pack not installed"));
    }) as never;
    const callsBefore = calls.length;
    const guardNull = await packRequest(inv, null, "pronunciation_demo", {}).catch(
      (e: Error) => "REJECTED:" + e.message,
    );
    logline("P4 packRequest(packId=null) -> " + JSON.stringify(guardNull) + " inv calls=" + (calls.length - callsBefore));
    expect(calls.length).toBe(0); // the guard refuses BEFORE any request
    calls.length = 0;
    const doomed = await packRequest(inv, "org.openlanguage.ru-ru.reference", "pronunciation_demo", {}).catch(
      (e: Error) => "REJECTED:" + e.message,
    );
    logline("P4 packRequest(packId=selected) -> " + JSON.stringify(doomed) + " inv calls=" + calls.length);
    expect(calls.length).toBe(1); // the doomed read DOES reach the bridge when a pack is selected
    // The engine token comes back as a REJECTION, never as PackRequest.error, so the
    // caller's ok:false arm can only ever carry the guard's own constant.
    expect(String(doomed).startsWith("REJECTED:")).toBe(true);
    const onlyErr = guardNull && typeof guardNull === "object" ? (guardNull as { error: string }).error : "";
    expect(onlyErr.length > 0).toBe(true);
    logline("P4 the ok:false error arm is a constant, never an engine token: " + JSON.stringify(onlyErr));
  });
});
