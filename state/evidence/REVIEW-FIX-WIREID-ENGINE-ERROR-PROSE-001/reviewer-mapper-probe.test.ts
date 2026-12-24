/**
 * REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001 — reviewer-authored direct-call
 * probe of the failure-copy mapper (frontend leg). SCRATCH ARTIFACT: lives in
 * a detached throwaway worktree at the code commit, never committed.
 *
 * Family: JS direct function calls (the lane's family is Rust runtime pins).
 * Pins:
 *  P1 non-vacuity of strategy choice — an id-bearing message keeps the raw id
 *     after errorMessage (the mapper CANNOT rescue it → the fix had to be
 *     engine-side; a frontend rewrite rule (strategy b) was never needed).
 *  P2 the fixed engine copy passes through id-free and in the already-pinned
 *     "<context>: pack not installed" shape (path-view.test.tsx:703).
 *  P3 the pinned invariants are intact at this tree: exact-token mapping for
 *     "no active language pack" and the F-1 strip-before-translate order.
 *  P4 the hyphen-guard: single-word prose roots keep their wording.
 */
import { describe, expect, it } from "vitest";
import { errorMessage, explainPackAbsence, NO_ACTIVE_PACK } from "./primitives";

const SENTINEL = "org.openlanguage.wireid-probe";

describe("REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001 reviewer mapper probe", () => {
  it("P1: an id-bearing message keeps the raw id — the mapper cannot rescue it", () => {
    const out = errorMessage(
      new Error(`current-plan failed: pack ${SENTINEL} not installed`),
      "Could not load your plan",
    );
    expect(out).toBe(`Could not load your plan: pack ${SENTINEL} not installed`);
    expect(out).toContain(SENTINEL); // proves engine-side convergence was load-bearing
  });

  it("P2: the canonical post-fix message passes through id-free in the pinned shape", () => {
    const out = errorMessage(
      new Error("current-plan failed: pack not installed"),
      "Could not load your plan",
    );
    expect(out).toBe("Could not load your plan: pack not installed");
    expect(out).not.toContain("org.openlanguage");
    // the shape already pinned by path-view.test.tsx:703:
    expect(errorMessage("pack not installed", "Could not record the section review")).toBe(
      "Could not record the section review: pack not installed",
    );
  });

  it("P3: exact-token mapping and the F-1 strip-first order are untouched", () => {
    expect(explainPackAbsence("no active language pack")).toBe(NO_ACTIVE_PACK);
    // strip BEFORE translate (FIX-ERROR-TEXT-HOME-002 F-1): the wrapped token
    // still becomes the honest sentence, never the bare token:
    expect(errorMessage(new Error("word-card failed: no active language pack"))).toBe(
      NO_ACTIVE_PACK,
    );
  });

  it("P4: single-word prose roots keep their wording (hyphen guard)", () => {
    expect(errorMessage(new Error("fetch failed: pack not installed"))).toBe(
      "fetch failed: pack not installed",
    );
  });
});
