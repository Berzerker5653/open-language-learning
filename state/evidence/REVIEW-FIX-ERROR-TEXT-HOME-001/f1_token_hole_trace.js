// F-1 trace: composes the SHIPPED rules of apps/desktop/src/app/primitives.ts.
// The regex literal and the token list are read out of the source file at run
// time (not retyped), so this trace cannot drift from what is on main.
// (ESM: the repo package.json sets "type": "module".)
import { readFileSync } from "node:fs";

const src = readFileSync("/home/hunter/game-dev/LTS/apps/desktop/src/app/primitives.ts", "utf8");
const rxLiteral = src.match(/const ENGINE_COMMAND_NOISE = (\/.*\/);/)[1];
const RX = eval(rxLiteral);
const tokens = src
  .match(/const PACK_ABSENCE_TOKENS = \[(.*?)\] as const;/s)[1]
  .split(",")
  .map((s) => s.trim().replace(/^"|"$/g, ""))
  .filter(Boolean);
const NO_ACTIVE_PACK = src.match(/export const NO_ACTIVE_PACK =\s*\n?\s*"([^"]+)";/)[1];

function explainPackAbsence(e) {
  const m = e instanceof Error ? e.message : String(e);
  return tokens.includes(m) ? NO_ACTIVE_PACK : m;
}
function errorMessage(e, context) {
  const m = explainPackAbsence(e).replace(RX, "");
  return context ? `${context}: ${m}` : m;
}

console.log("regex literal read from source :", rxLiteral);
console.log("token list read from source    :", JSON.stringify(tokens));
console.log("");
for (const [msg, label] of [
  ["story-list failed: no active language pack", "story-list, no pack (F-1)"],
  ["word-card failed: no active language pack", "word-card, no pack (F-1)"],
  ["story-view failed: no active language pack", "story-view, no pack (F-1)"],
  ["story-list failed: no such unit", "story-list, normal failure"],
  ["no active language pack", "bare token (non-IPC path)"],
  [
    "speech-audio failed: media-asset-missing: This pack does not ship audio for this item.",
    "audio chain (delta 2)",
  ],
]) {
  console.log(label.padEnd(28), "->", JSON.stringify(errorMessage(new Error(msg))));
}
