// Temporary reviewer probe for REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001 (uncommitted,
// scratch worktree only; source banked in the review evidence dir).
// Banks the #speech-model option TEXTS/VALUES extracted with the shipped pin's EXACT
// regexes so the pre-fix vs post-fix received data is visible without vitest diff truncation.
import { it } from "vitest";
import { appendFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { Settings } from "./settings";
import { settingsTestBase as base } from "./settings-test-fixture";

const OUT = process.env["REV_PROBE_OUT"] ?? "/tmp/revprobe.jsonl";
const RAW = "org.openlanguage.speech.whisper-ggml-tiny";
const MAPPED = "Whisper Tiny \u2014 smallest, lightest";

it("banks #speech-model option texts via the pin's exact extraction", () => {
  const html = renderToStaticMarkup(<Settings {...base} />);
  const picker = html.match(/<select id="speech-model"[^>]*>([\s\S]*?)<\/select>/);
  if (!picker) throw new Error("GLOBAL PICKER MISSING");
  const body = picker![1] ?? "";
  const texts = [...body.matchAll(/<option\b[^>]*>([\s\S]*?)<\/option>/g)].map((t) => t[1] ?? "");
  const values = [...body.matchAll(/<option\b[^>]*value="([^"]+)"/g)].map((v) => v[1] ?? "");
  appendFileSync(
    OUT,
    JSON.stringify({
      ts: process.env["REV_PROBE_LABEL"] ?? "?",
      text_count: texts.length,
      value_count: values.length,
      texts,
      values,
      raw_id_in_texts: texts.some((t) => t.includes(RAW)),
      mapped_label_in_texts: texts.some((t) => t.includes(MAPPED)),
      raw_id_in_values: values.includes(RAW),
    }) + "\n",
  );
});
