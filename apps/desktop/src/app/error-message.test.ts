/**
 * FIX-ERROR-TEXT-HOME-001 (program review §5 tail): the pins for the ONE home
 * that turns a caught `unknown` into learner-facing copy. Every sanitization
 * or localization rule belongs here — never re-invented per call site.
 */
import { describe, expect, it } from "vitest";
import { audioFailureMessage, isMediaMissing } from "../speech-readiness";
import { errorMessage, explainPackAbsence, NO_ACTIVE_PACK } from "./primitives";

describe("errorMessage — the single render home", () => {
  it("renders an Error's message exactly like the String(e) bodies it replaced", () => {
    expect(errorMessage(new Error("the pack file is corrupt"))).toBe("the pack file is corrupt");
  });

  it("renders a non-Error throw as text", () => {
    expect(errorMessage("boom")).toBe("boom");
    expect(errorMessage(undefined)).toBe("undefined");
  });

  it("keeps each site's friendly prefix, spelled one way", () => {
    expect(errorMessage(new Error("offline"), "The pack list could not be re-read")).toBe(
      "The pack list could not be re-read: offline",
    );
    expect(errorMessage("offline", "consent could not be stored")).toBe(
      "consent could not be stored: offline",
    );
  });

  it("answers the engine's bare pack-absence token with the sentence that names the fix", () => {
    expect(errorMessage("no active language pack")).toBe(NO_ACTIVE_PACK);
    expect(explainPackAbsence("no active language pack")).toBe(NO_ACTIVE_PACK);
  });

  it("cuts the engine's internal command id out of a wrapped failure", () => {
    expect(errorMessage(new Error("story-view failed: no such unit"))).toBe("no such unit");
    expect(errorMessage(new Error("install-catalog-pack failed:   install cancelled"))).toBe(
      "install cancelled",
    );
  });

  it("leaves prose the engine wrote itself alone", () => {
    expect(errorMessage(new Error("fetch failed: connection reset"))).toBe(
      "fetch failed: connection reset",
    );
    expect(errorMessage("install failed")).toBe("install failed");
  });

  it("reveals the honest audio token a command wrapper used to bury", () => {
    // K-78/ADR-0024: the media-missing sentence is the only audio-block copy,
    // and the frontend branches on its token. A wrapped failure used to defeat
    // the token split and print the whole raw chain to the learner.
    const wrapped = new Error(
      "speech-audio failed: media-asset-missing: This pack does not ship audio for this item.",
    );
    expect(isMediaMissing(errorMessage(wrapped))).toBe(true);
    expect(audioFailureMessage(errorMessage(wrapped))).toBe(
      "This pack does not ship audio for this item.",
    );
  });

  it("prefixes a sanitized message, not the engine internals", () => {
    expect(errorMessage(new Error("word-card failed: pack not installed"), "The card opened")).toBe(
      "The card opened: pack not installed",
    );
  });

  it("translates the pack-absence token even when a command wrapper welds it on", () => {
    // FIX-ERROR-TEXT-HOME-002 (F-1, P1): translation used to run BEFORE the
    // command-id strip, so an engine-wrapped token was stripped down to the bare
    // token and printed raw — the dead end NO_ACTIVE_PACK exists to close. The
    // census (state/evidence/REVIEW-FIX-ERROR-TEXT-HOME-001/f1_wrapper_census.py)
    // proves the engine wraps it from eight kebab commands; three shapes pinned.
    expect(errorMessage(new Error("story-list failed: no active language pack"))).toBe(
      NO_ACTIVE_PACK,
    );
    expect(errorMessage(new Error("word-card failed: no active language pack"))).toBe(
      NO_ACTIVE_PACK,
    );
    expect(errorMessage(new Error("story-view failed: no active language pack"))).toBe(
      NO_ACTIVE_PACK,
    );
  });

  it("prefixes the translated sentence, never the bare wrapped token", () => {
    expect(
      errorMessage(
        new Error("story-view failed: no active language pack"),
        "The story did not open",
      ),
    ).toBe(`The story did not open: ${NO_ACTIVE_PACK}`);
  });
});
