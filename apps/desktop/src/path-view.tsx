/**
 * The Today tab's unit path (PATH-VIEW-001 family): node wire type, section
 * grouping, geometry, glyphs and the PathView component. Carved out of
 * home.tsx by SPLIT-REACT-SURFACES-001 phase 1 (review §5): zero behavior
 * change — same code, same semantics, relocated; home.tsx re-exports every
 * previously exported symbol (the app/primitives compatibility pattern).
 */
import { useEffect, useRef, useState, type CSSProperties } from "react";
import { BAND_HEADERS, bandHeader } from "./goal-map";

/**
 * PATH-VIEW-001 (PROGRESS-PATH-DESIGN-001.md phase 1): one unit node on the
 * Today tab's path, exactly as the `unit_path` command reports it. The view
 * derives NOTHING: locked/done/current/review-due all come from the engine's
 * existing gating, mastery, plan and scheduler state (no new engine, and
 * `done` is evidence-backed by construction — the red test for attendance-
 * only lives on the Rust side where the flag is computed).
 */
export interface UnitPathNode {
  pack_id: string;
  unit_id: string;
  title: string;
  summary: string;
  band: string | null;
  /** PATH-NODE-TYPES-001: the engine-derived activity kind — letters |
   * listening | speaking | words — computed from pack activity data only
   * (`unit_kind` in lib.rs; review stays a STATE, never a kind). The ring
   * center shows the kind pictogram; state stays in ring/fill/captions. */
  kind: string;
  locked: boolean;
  done: boolean;
  current: boolean;
  review_due: boolean;
  due_count: number;
  /** PATH-VISUAL-001: started but unproven — the learner has MET at
   * least one ref (completed encounter) or already holds evidence on one.
   * The ring renders partially filled; `done` stays evidence-only. */
  in_progress: boolean;
  /** PATH-VISUAL-001: evidence-backed proven refs over scheduled refs —
   * the ring's fill fraction, and the reason the section counter can say
   * "0 done" honestly while a visited unit still LOOKS visited. */
  refs_done: number;
  refs_total: number;
  unlock_hint: string | null;
}

/**
 * PATH-WHATSNEXT-001 (the Codemm rule): exactly ONE current offer, computed
 * engine-side by `current_offer` — a due review first, otherwise the next
 * ready unit's introduction step. The UI composes the sentence; the engine
 * owns the answer, so the after-session card, the Today strip and the path
 * pin can never disagree.
 */
export interface NextOffer {
  kind: "review" | "introduction";
  unit_id: string;
  title: string;
  minutes: number;
  /** Scheduler due-row sum over finished path units (sum of the unit_path
   * nodes' `due_count`) — NOT today's plan count; kept off-screen as a
   * number since REVIEW-COUNT-CONSISTENCY-001 (see the plan-strip note). */
  total_due: number;
}

/** "Next: <what, roughly how long>" — the phase-2 sentence, pack words for
 * the unit title, honest shape-names only. */
export function offerLabel(o: NextOffer): string {
  return o.kind === "review"
    ? `Next: review ${o.title} · about ${o.minutes} minutes`
    : `Next: ${o.title} — new material · about ${o.minutes} minutes`;
}

/** PATH-SECTIONS-DEDUP-001 (owner dogfood 2026-11-22 complaint 09a): path
 * sections are the CANONICAL band ladder — every band appears exactly once
 * and every unit maps INTO its band, never beside it. The old rule grouped
 * CONSECUTIVE nodes of one band, so the nine late-appended journey units
 * (pack files 810–818: A2 past-events, B1 practical-problems, B2
 * style-register — all honestly banded, all at the tail of file order)
 * spawned a second A2/B1/B2 row under the main ladder. Grouping is now by
 * band with a fixed section order: the BAND_HEADERS ladder (on-ramp → C2 →
 * unlabeled), then any custom pack band in first-occurrence order.
 * PATH-LOCK-ORDER-001 (owner phone 2026-11-23: two locked number-words
 * nodes rendered above the pin): inside a section the MARKET LOCK RULE
 * orders the rows — proven-done first, then open (frontier-side) nodes,
 * then locked strictly last. The sort is stable, so curriculum order
 * survives inside each group; what it can no longer do is let pack FILE
 * numbering place a gated unit above the unlocked units it waits for
 * (files 000–009 words are goal-gated on the 010+ Cyrillic units — the
 * gate is honest, the file placement was not; see state/notes/
 * PATH-LOCK-ORDER-001.md). The section `band`
 * stays the pack's own raw string (first occurrence) so data-band selectors
 * and the pinned-section logic are unchanged. */
export function pathSections(nodes: UnitPathNode[]): { band: string; nodes: UnitPathNode[] }[] {
  const ladder = Object.keys(BAND_HEADERS);
  const byKey = new Map<string, { band: string; nodes: UnitPathNode[]; rank: number }>();
  for (const n of nodes) {
    const raw = n.band && n.band.trim() ? n.band : "other";
    const key = raw.trim().toLowerCase();
    let section = byKey.get(key);
    if (!section) {
      const rung = ladder.indexOf(key);
      section = {
        band: raw,
        nodes: [],
        // Canonical ladder first; unknown pack bands follow it in
        // first-occurrence order ("other", a known rung, still sorts last).
        rank: rung >= 0 ? rung : ladder.length + byKey.size,
      };
      byKey.set(key, section);
    }
    section.nodes.push(n);
  }
  return [...byKey.values()]
    .sort((a, b) => a.rank - b.rank)
    .map((s) => ({
      band: s.band,
      // PATH-LOCK-ORDER-001: done -> open -> locked. Stable sort, so
      // curriculum order holds inside each group; a locked node can never
      // ride above the frontier it waits behind, whatever the pack's file
      // numbering says.
      nodes: [...s.nodes].sort((a, b) => pathOrderRank(a) - pathOrderRank(b)),
    }));
}

/** PATH-LOCK-ORDER-001: the market lock rule's display ranks — proven-done
 * history at the top (0), the open frontier run in the middle (1), locked
 * strictly at the bottom (2). `review-due` is a done node's state, so it
 * rides group 0; an engine-`current` or in-progress node is open. */
function pathOrderRank(n: UnitPathNode): number {
  if (n.done) return 0;
  if (n.locked) return 2;
  return 1;
}

/** FIX-M1-PATH-VIS-001 (LEARNER-REVIEW-M1-001 D-003): how many locked units
 * past the frontier stay on screen. The pack catalog is 818 units, and the
 * open band used to render every one of them: a from-zero learner read
 * "carbon economics" and "thesis defense" as today's roadmap, so the locked
 * far-future mass WAS the screen (the IA rule is open AT the frontier,
 * locked strictly below). Two neighbours is enough to show the road
 * continues and to carry the honest unlock reason; nothing further ahead may
 * title itself before its band is within reach. */
export const PATH_FUTURE_WINDOW = 2;

/** Index of the first HIDDEN node in one open band: all done/open nodes plus
 * `PATH_FUTURE_WINDOW` immediately-adjacent locked nodes stay visible
 * (history above is the learner's own record); every node past that is
 * collapsed into a counted group row that names no future titles. A band
 * with no open frontier still shows its first gate plus one neighbour.
 * PATH-LOCK-ORDER-001 guarantees done -> open -> locked order, so the cut is
 * always a prefix and never hides history. */
export function pathTailCutoff(nodes: UnitPathNode[]): number {
  let frontier = -1;
  nodes.forEach((n, i) => {
    if (!n.locked) frontier = i;
  });
  return Math.max(0, Math.min(nodes.length, frontier + 1 + PATH_FUTURE_WINDOW));
}

/** One honest state per node for styling and the mobile audit. Locked wins
 * over everything (a locked node is never clickable), the pin over done.
 * PATH-VISUAL-001: `in-progress` (started but unproven) ranks below the
 * pin — a pinned unit that was also visited still shows its fill ring,
 * because the ring fraction rides refs_done/refs_total in the markup,
 * not this label. */
export function pathNodeState(n: UnitPathNode): string {
  if (n.locked) return "locked";
  if (n.current) return "current";
  if (n.done) return n.review_due ? "review-due" : "done";
  if (n.in_progress) return "in-progress";
  return "ready";
}

/** PATH-NODE-TYPES-001 (the market sheet: Duolingo's pictogram grammar):
 * the ring center carries WHAT the unit teaches — a drawn SVG pictogram
 * for the engine-derived `kind` — while the state layer (ring fill,
 * color, halo, pin, lock, check, captions) stays the ONLY thing that says
 * where the learner is. The identical `•/○/◉/⟳` text dots are gone. */
export const PATH_KIND_NAMES: Record<string, string> = {
  letters: "Letters",
  listening: "Listening",
  speaking: "Speaking",
  words: "Words",
  // UNIT-CAPSTONE-001: the section checkpoint (Busuu Checkpoint pattern).
  capstone: "Section review",
};

/** The pictograms — drawn (never emoji), currentColor like PathLockGlyph
 * so the state color rules keep painting them, aria-hidden because the
 * row spells the kind in words (the sr-only word in the node body).
 * `review` is a STATE glyph and rides the same drawer. */
function PathGlyph({ glyph }: { glyph: string }) {
  return (
    <svg viewBox="0 0 16 16" className="path-node-glyph" data-glyph={glyph} aria-hidden="true">
      {glyph === "listening" ? (
        <>
          <path
            d="M3.2 11.4v-2.9a4.8 4.8 0 0 1 9.6 0v2.9"
            fill="none"
            strokeWidth="1.5"
            stroke="currentColor"
          />
          <rect x="2" y="10" width="2.6" height="4.4" rx="1.1" fill="currentColor" />
          <rect x="11.4" y="10" width="2.6" height="4.4" rx="1.1" fill="currentColor" />
        </>
      ) : glyph === "speaking" ? (
        <>
          <rect x="6.4" y="1.8" width="3.2" height="7.4" rx="1.6" fill="currentColor" />
          <path
            d="M4.3 8a3.7 3.7 0 0 0 7.4 0M8 11.7v2.1M6 13.8h4"
            fill="none"
            strokeWidth="1.4"
            stroke="currentColor"
          />
        </>
      ) : glyph === "letters" ? (
        <path
          d="M3.4 13.2 8 2.8l4.6 10.4M5.3 9.7h5.4"
          fill="none"
          strokeWidth="1.5"
          stroke="currentColor"
        />
      ) : glyph === "review" ? (
        <>
          <path
            d="M12.8 8a4.8 4.8 0 1 1-1.9-3.8"
            fill="none"
            strokeWidth="1.5"
            stroke="currentColor"
          />
          <path d="M13.4 2 11.4 4.6l2.7.6z" fill="currentColor" />
        </>
      ) : glyph === "capstone" ? (
        // UNIT-CAPSTONE-001: the checkpoint flag — the market's
        // Checkpoint/Milestone grammar (Busuu, Rosetta), drawn like every
        // other glyph here, never a trophy or badge (ADR-0002).
        <>
          <path
            d="M5 14.2V2.6"
            fill="none"
            strokeWidth="1.5"
            stroke="currentColor"
            strokeLinecap="round"
          />
          <path d="M5 3.1h6.8l-1.9 2.2 1.9 2.2H5z" fill="currentColor" />
        </>
      ) : (
        // words, and any kind we do not know yet: the open book.
        <>
          <path
            d="M8 4.3C6.9 3.4 4.9 3 2.6 3.2v9c2.3-.2 4.3.2 5.4 1.1 1.1-.9 3.1-1.3 5.4-1.1v-9c-2.3-.2-4.3.2-5.4 1.1z"
            fill="none"
            strokeWidth="1.4"
            stroke="currentColor"
          />
          <path d="M8 4.3v9" fill="none" strokeWidth="1.4" stroke="currentColor" />
        </>
      )}
    </svg>
  );
}

/** PATH-VISUAL-001 winding track: node sway follows a smooth wave down
 * the column (Duolingo's grammar), never random jitter — deterministic
 * from the node index so the mobile audit and the vitest contract see
 * the same geometry every run. */
export const PATH_SWAY_AMP_PX = 34;
/** Nominal row pitch the connector stub angles are computed against.
 * The stubs hang off the ring itself, so when a row grows (a long title
 * or an unlock hint) the wave still reads continuous. */
export const PATH_ROW_PITCH_PX = 76;
export function pathSway(index: number): number {
  return Math.round(PATH_SWAY_AMP_PX * Math.sin((index * 2 * Math.PI) / 6));
}

/**
 * PATH-CONNECT-PILL-001 (R5): every `letters` unit once rendered the SAME
 * "A" pictogram — ten Cyrillic-letter nodes in a row all read "A", which
 * is what the owner saw. The market grammar (Duolingo's unit circles)
 * shows the unit's OWN head letter. The pack's letter units all name
 * their letters in the title ("Printed Cyrillic: Б б, В в…"); the first
 * letter after the colon is that unit's typed glyph. No colon (or a
 * non-letter unit) falls back to the kind pictogram.
 */
export function pathTypedLetterGlyph(title: string): string | null {
  const m = /[:：]\s*(\p{L})/u.exec(title);
  return m?.[1] ?? null;
}

/** The lock on a locked node — drawn, never an emoji (the ring itself
 * is the state; this just names WHY the node is inert). */
function PathLockGlyph() {
  return (
    <svg viewBox="0 0 16 16" className="path-node-lock" aria-hidden="true">
      <path d="M5 7V5a3 3 0 0 1 6 0v2" fill="none" strokeWidth="1.6" stroke="currentColor" />
      <rect x="3.5" y="7" width="9" height="6.5" rx="1.4" fill="currentColor" />
    </svg>
  );
}

/** UNIT-CAPSTONE-001: the honest facts of a just-finished section review
 * (engine-counted, never UI-claimed). The path renders one calm line from
 * these when the review did NOT pass, and the quiet unit-finish card when
 * it did (WARM-MOMENTS-001, ADR-0002 amended: honest warmth, still no
 * congrats, no XP, no celebration tokens). */
export interface CapstoneResult {
  passed: boolean;
  items: number;
  correct: number;
  /** The section's own friendly name, from the pack's band ladder. */
  friendly: string;
  /** WARM-MOMENTS-001: the section's band key — the finish card finds its
   * section in `pathSections` by this, never by string-matching `friendly`. */
  band: string;
  /** Set when the review could not be served or recorded at all — the
   * banner then attributes the failure instead of faking a score line. */
  error?: string;
}

/**
 * The path itself: a scrolling journey of unit nodes. Only the section that
 * holds the pin is open by default — the pack carries 818 units and the
 * design's rule is "the screen never shows 818 dots" — every other section
 * collapses to its header with a done-count and opens on tap (a real
 * control, 44px+ tall). Locked-ahead units stay VISIBLE and dim, each naming
 * what unlocks it in the pack's own words; done units re-light with a
 * review-due count; scrolling up is the visible history of what was learned.
 */
export function PathView({
  nodes,
  scrollToUnit,
  nextOffer,
  onStartCapstone,
  capstoneResult,
  startPlan,
  startPlanLabel,
}: {
  nodes: UnitPathNode[];
  /// PATH-WHATSNEXT-001: when set (the after-session moment), the path
  /// brings THIS unit's node into view — the offer and the map are one
  /// answer, never two.
  scrollToUnit?: string | null;
  /// PATH-PIN-CONSISTENCY-001 (owner dogfood 2026-11-22 complaint 10):
  /// the single current offer from `current_offer`. When it names a unit
  /// OTHER than the pinned one, it rides a "next up" chip in the path
  /// header — the market pattern (pin on the trail, action chip in the
  /// header strip) — never as the track pin.
  nextOffer?: NextOffer | null;
  /// UNIT-CAPSTONE-001: the action behind an unlocked, not-yet-passed
  /// capstone node — the app opens the engine-built section review.
  onStartCapstone?: (node: UnitPathNode) => void;
  /// UNIT-CAPSTONE-001: facts from the review that just finished; the
  /// path states them once, calmly.
  capstoneResult?: CapstoneResult | null;
  /// TODAY-FIRSTSCREEN-001: the whatsnext CTA moved onto the pin — when
  /// today's plan is startable, the pill on the frontier node runs it.
  startPlan?: () => void;
  /// TODAY-FIRSTSCREEN-001: the CTA's scope wording (journey e pins that
  /// the begin action names how many activities and roughly how long).
  startPlanLabel?: string;
}) {
  const sections = pathSections(nodes);
  // PATH-PIN-CONSISTENCY-001: the pin is WHERE THE LEARNER IS, not what
  // the plan suggests next. Two contradictory markers on one track (the
  // owner's screenshot: node 1 honestly "In progress (3/4 learned)"
  // while "You are here" sat three nodes later on the next NEW-material
  // suggestion) read as "the course starts mid-branch". Rule: exactly
  // one pin, on the first IN-PROGRESS unit in rendered (ladder) order,
  // else the first not-done unlocked unit. A node the engine marks
  // current keeps its engine-honest current ring (never hidden — the
  // FIX-PATH-VISUAL-001-1 single-caption precedent stands) but never a
  // pin; the offer itself rides the header chip below.
  // Policy rationale lives in state/notes/PATH-PIN-CONSISTENCY-001.md.
  const openUnits = sections.flatMap((s) => s.nodes).filter((n) => !n.locked && !n.done);
  const pinTarget = openUnits.find((n) => n.in_progress)?.unit_id ?? openUnits[0]?.unit_id ?? null;
  const pinnedBand = pinTarget
    ? sections.find((s) => s.nodes.some((n) => n.unit_id === pinTarget))?.band
    : undefined;
  // TODAY-FIRSTSCREEN-001 (MARKET NAVIGATION RULES): the start action
  // lives ON the frontier. One pill rides the pinned node's row — the
  // whatsnext CTA moved here from mid-page Home, never duplicated.
  // Primary: today's plan. Fallback when the plan has nothing to start:
  // the pin's own section review, when one is unlocked and unpassed. A
  // pinned capstone node never gets a pill — it already wears its own
  // start control (UNIT-CAPSTONE-001), and two buttons on one node is
  // the duplication this card bans.
  const pinNode = pinTarget ? (nodes.find((n) => n.unit_id === pinTarget) ?? null) : null;
  const pinSectionCap =
    pinNode && pinNode.kind !== "capstone"
      ? ((sections.find((s) => s.nodes.some((n) => n.unit_id === pinTarget))?.nodes ?? []).find(
          (n) => n.kind === "capstone" && !n.locked && !n.done,
        ) ?? null)
      : null;
  const pillMode: "plan" | "capstone" | null =
    pinNode && pinNode.kind !== "capstone"
      ? startPlan
        ? "plan"
        : pinSectionCap && onStartCapstone
          ? "capstone"
          : null
      : null;
  // undefined = nobody has tapped yet, so the pinned section opens by
  // default; an explicit null collapses everything, an override re-opens
  // the tapped band even after the pack data refreshes underneath.
  const [bandOverride, setBandOverride] = useState<string | null | undefined>(undefined);
  // PATH-FEEL-MOTION-001 (Duolingo parity for the ROAD; ADR-0002 safe —
  // motion is not a reward mechanic):
  // - closingBand keeps the collapsing band's list MOUNTED for one short
  //   exit animation, then it unmounts: the collapse is seen, not just
  //   done. The timing matches the .path-nodes--closing keyframe (180ms)
  //   with slack; reduced-motion users pay at most this same 200ms.
  // - pressedUnit drives the node press on touch (browsers only honor
  //   :active on elements with handlers, and serve mode runs on phones).
  const [closingBand, setClosingBand] = useState<string | null>(null);
  const [pressedUnit, setPressedUnit] = useState<string | null>(null);
  // FIX-M1-PATH-VIS-001 (D-003): the learner's own taps that pull a band's
  // far-future tail into view (the "+ N later units" control). A band whose
  // tail was once opened stays open for the visit — collapsing it again
  // would hide units the learner is actively reading.
  const [expandedTails, setExpandedTails] = useState<Set<string>>(new Set());
  useEffect(() => {
    if (closingBand === null) return;
    const t = setTimeout(() => setClosingBand(null), 200);
    return () => clearTimeout(t);
  }, [closingBand]);
  if (sections.length === 0) return null;
  // PATH-LOCK-ORDER-001: the unlock reason renders ONCE per distinct gate
  // across the rendered path — sibling locked units that share one gate
  // (the owner's phone: two number-words nodes, the same sentence twice)
  // never repeat it under each other. Per-render Set: re-expanding another
  // band re-derives which reasons are on screen.
  const hintsShown = new Set<string>();
  const openBand =
    bandOverride === undefined ? (pinnedBand ?? sections[0]?.band ?? "") : bandOverride;

  const rootRef = useRef<HTMLElement | null>(null);
  // Two phases, because a collapsed section's node is NOT in the DOM yet:
  // open the offered node's section first, then scroll once it renders.
  // PATH-PIN-CONSISTENCY-001: one focus pipeline for both jump sources —
  // the after-session scroll (the scrollToUnit prop) and a next-up chip
  // tap (internal state) — so a tap opens a collapsed band then lands.
  const [focusUnit, setFocusUnit] = useState<string | null>(null);
  useEffect(() => {
    if (scrollToUnit) setFocusUnit(scrollToUnit);
  }, [scrollToUnit]);
  useEffect(() => {
    if (!focusUnit) return;
    const target = nodes.find((n) => n.unit_id === focusUnit);
    if (target) setBandOverride(target.band ?? "other");
  }, [focusUnit, nodes]);
  useEffect(() => {
    if (!focusUnit) return;
    const el = rootRef.current?.querySelector(`[data-unit="${focusUnit}"]`);
    if (el && typeof el.scrollIntoView === "function") el.scrollIntoView({ block: "center" });
  }, [focusUnit, openBand, nodes]);
  // PATH-PIN-CONSISTENCY-001: auto-scroll on load lands a little BEFORE
  // the pin (the pin centered, never glued to the top edge) so the
  // completed/started context above the pin stays visible — the learner
  // reads their history INTO the pin instead of arriving at a bare node.
  const autoScrolled = useRef<string | null>(null);
  useEffect(() => {
    if (scrollToUnit) return; // the after-session jump owns the scroll
    if (!pinTarget || autoScrolled.current === pinTarget) return;
    autoScrolled.current = pinTarget;
    const el = rootRef.current?.querySelector(`[data-unit="${pinTarget}"]`);
    if (el && typeof el.scrollIntoView === "function") el.scrollIntoView({ block: "center" });
  }, [pinTarget, scrollToUnit]);
  // PATH-FEEL-SCROLL-001 (Duolingo parity for the viewport): the journey
  // opens centered on the pin (the auto-scroll above) AND once the learner
  // scrolls their spot away, a floating "jump to my spot" arrow fades in,
  // pointing back toward it. The IntersectionObserver watches the pinned
  // node against the VIEWPORT — it works whether the page or a container
  // scrolls — and boundingClientRect tells whether my-spot is above or
  // below the current view so the arrow points the right way. A manually
  // collapsed band unmounts the pin node: my-spot is not on screen either,
  // so the arrow re-opens the band instead of scrolling.
  const [pinOffscreen, setPinOffscreen] = useState<"above" | "below" | null>(null);
  useEffect(() => {
    if (!pinTarget || typeof IntersectionObserver === "undefined") {
      setPinOffscreen(null);
      return;
    }
    const el = rootRef.current?.querySelector(`[data-unit="${pinTarget}"]`);
    if (!el) {
      setPinOffscreen("above");
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        const e = entries[entries.length - 1];
        if (!e) return;
        setPinOffscreen(e.isIntersecting ? null : e.boundingClientRect.top > 0 ? "below" : "above");
      },
      { threshold: 0 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [pinTarget, openBand, nodes]);
  const jumpToPin = () => {
    if (!pinTarget) return;
    const el = rootRef.current?.querySelector(`[data-unit="${pinTarget}"]`);
    if (!el) {
      // The pinned band was collapsed under us: opening it puts the pin
      // back in the DOM (and the next observer pass re-arms the arrow).
      setBandOverride(pinnedBand ?? null);
      return;
    }
    const reduce =
      typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" });
  };
  // WARM-MOMENTS-001 (ADR-0002 amended, calm-but-warm): the unit-finish
  // moment. A PASSED section review gets one quiet card — what was
  // completed, the honest numbers behind it, and the next section with
  // its LIVE lock state. Everything on the card is read from nodes the
  // engine already reported; the view invents nothing, and the copy
  // stays token-free (no congrats/XP/badge/celebration — the presence
  // test and the absence test live together in path-view.test.tsx).
  const finishBand =
    capstoneResult && capstoneResult.passed && !capstoneResult.error
      ? capstoneResult.band.trim().toLowerCase()
      : null;
  const finishIdx = finishBand
    ? sections.findIndex((s) => s.band.trim().toLowerCase() === finishBand)
    : -1;
  const finishSection = finishIdx >= 0 ? sections[finishIdx] : null;
  const finishUnits = finishSection
    ? finishSection.nodes.filter((n) => n.kind !== "capstone" && n.done).length
    : 0;
  const finishPool = finishSection?.nodes.find((n) => n.kind === "capstone") ?? null;
  const nextSection = finishIdx >= 0 ? (sections[finishIdx + 1] ?? null) : null;
  // "Open on the path" only when the engine says at least one node of the
  // next section is actually unlocked — never a claimed unlock.
  const nextOpen = nextSection ? nextSection.nodes.some((n) => !n.locked) : false;
  const nextHeader = nextSection ? bandHeader(nextSection.band) : null;
  return (
    <section aria-label="Your path" className="unit-path" data-testid="unit-path" ref={rootRef}>
      <h2>Your path</h2>
      <p className="meta">
        <small>What you have completed, where you are now, and where this leads.</small>
      </p>
      {capstoneResult && capstoneResult.passed && !capstoneResult.error ? (
        // WARM-MOMENTS-001: the quiet unit-finish card (ADR-0002
        // amendment). Honest warmth only — engine numbers, friendly
        // section names, live lock state for what is next.
        <div className="path-finish" data-testid="unit-finish-moment" role="status">
          <h3>{`Section complete — ${capstoneResult.friendly}`}</h3>
          <p>
            {`Well done — ${capstoneResult.friendly} is finished. Section review recorded — ${capstoneResult.correct} of ${capstoneResult.items} recalled.`}
          </p>
          {finishSection ? (
            <p className="meta">
              {`What you learned: ${finishUnits} ${finishUnits === 1 ? "unit" : "units"} completed, `}
              {finishPool && finishPool.refs_total > 0
                ? `${finishPool.refs_done} of ${finishPool.refs_total} letters and words proved by your own answers.`
                : "this section taught more than directly recallable letters and words."}
            </p>
          ) : null}
          {nextHeader ? (
            <p className="meta">
              {`Up next: ${nextHeader.friendly ?? nextHeader.label} — ${nextOpen ? "open on the path below." : "still ahead."}`}
            </p>
          ) : (
            <p className="meta">This is the last section of this pack — reviews keep it fresh.</p>
          )}
        </div>
      ) : capstoneResult ? (
        // UNIT-CAPSTONE-001: a non-passed or failed review states one
        // plain factual line. The celebration lives ONLY on the finish
        // card above; a failed sitting is a fact, never a scold.
        <p className="path-capstone-result" data-testid="path-capstone-result" role="status">
          {capstoneResult.error
            ? `Could not record the section review: ${capstoneResult.error}`
            : `Section review recorded — ${capstoneResult.correct} of ${capstoneResult.items} recalled. Not passed yet — keep practicing this section, then run the review again.`}
        </p>
      ) : null}
      {nextOffer && nextOffer.unit_id !== pinTarget ? (
        // PATH-PIN-CONSISTENCY-001: the recommendation lives in the
        // header strip, never on the track — the pin stays the single
        // "where I am" marker. Tapping the chip jumps the journey to
        // the offered unit (its band opens first if collapsed).
        <button
          type="button"
          className="path-next-up"
          data-testid="path-next-up"
          onClick={() => setFocusUnit(nextOffer.unit_id)}
        >
          Next up: {nextOffer.title} · ~{nextOffer.minutes} min
        </button>
      ) : null}
      {pinTarget ? (
        // PATH-FEEL-SCROLL-001: the market's viewport pattern — invisible
        // while my-spot is on screen, a floating circle bottom-right once
        // the observer says it is not, arrow pointing toward it (CSS
        // never display:none: opacity+visibility only, no layout shift).
        <button
          type="button"
          className="path-jump-to-pin"
          data-testid="path-jump-to-pin"
          data-visible={pinOffscreen ? "true" : "false"}
          data-dir={pinOffscreen ?? "above"}
          aria-label="Jump to my spot"
          onClick={jumpToPin}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path
              d="M12 19V6M5.5 12.5 12 6l6.5 6.5"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.4"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
      ) : null}
      {sections.map((s) => {
        const header = bandHeader(s.band);
        const isOpen = openBand === s.band;
        // FIX-M1-PATH-VIS-001 (D-003): inside the open band the learner sees
        // their own history, the frontier, and PATH_FUTURE_WINDOW locked
        // neighbours — nothing further. The rest collapses to one counted row
        // that names no future titles (a band whose tail the learner opened
        // by hand, or a jump target sitting in the tail, stays expanded).
        // FIX-M1-PATH-VIS-1 (S-D1): the list only mounts for the open band
        // (or its brief closing animation). A band whose <ol> never mounts
        // renders ZERO rows, so its counted row must count the WHOLE band —
        // the old `nodes.length - cut` left PATH_FUTURE_WINDOW units of every
        // closed band rendered nowhere and counted nowhere, breaking the
        // learner's header arithmetic (header total = rendered rows + count).
        const bandRendered = isOpen || closingBand === s.band;
        const cut = pathTailCutoff(s.nodes);
        const tailExpanded =
          expandedTails.has(s.band) ||
          (focusUnit !== null && s.nodes.slice(cut).some((n) => n.unit_id === focusUnit));
        const visibleNodes = tailExpanded ? s.nodes : s.nodes.slice(0, cut);
        const laterUnits = bandRendered ? s.nodes.length - visibleNodes.length : s.nodes.length;
        // PATH-VISUAL-001: the counter counts PROVEN-DONE only — refs the
        // learner actually proved — never visits or encounters.
        // UNIT-CAPSTONE-001: every section's capstone node is one of the
        // nodes counted, and passing it flips the LAST slot; the label
        // says "done", never "units done", because the checkpoint is not
        // a unit.
        const doneCount = s.nodes.filter((n) => n.done).length;
        return (
          <div key={s.band} className="path-section" data-band={s.band}>
            <button
              type="button"
              className="path-section-toggle"
              aria-expanded={isOpen}
              onClick={() => {
                if (isOpen) {
                  setClosingBand(s.band);
                  setBandOverride(null);
                } else {
                  setClosingBand(null);
                  setBandOverride(s.band);
                }
              }}
            >
              <span className="path-section-name">{header.friendly ?? header.label}</span>
              <small className="path-section-cefr">{header.cefr ?? header.gloss}</small>
              {/* TODAY-SLIM-001: a band states its progress ONCE. A band
                  with a counted tail is stated by that counted row alone
                  ("0/91 done" + "+ 91 later units" said the same band
                  twice on day 1); only a band whose rows are all on
                  screen gets the header's done-count, and a band with no
                  proven-done units and nothing to count states none. */}
              {doneCount > 0 && laterUnits === 0 ? (
                <span className="path-section-count">
                  {doneCount}/{s.nodes.length} done
                </span>
              ) : null}
            </button>
            {isOpen || closingBand === s.band ? (
              <ol
                className={`path-nodes${isOpen ? "" : " path-nodes--closing"}`}
                data-closing={isOpen ? undefined : "true"}
              >
                {visibleNodes.map((n, i) => {
                  const state = pathNodeState(n);
                  const fill = n.refs_total > 0 ? Math.min(1, n.refs_done / n.refs_total) : 0;
                  // PATH-CONNECT-PILL-001 (R5): a letters unit shows its OWN
                  // head letter (typed) instead of the shared "A" pictogram.
                  const typedLetter = n.kind === "letters" ? pathTypedLetterGlyph(n.title) : null;
                  // The winding geometry: a deterministic sway wave, and
                  // dashed connector stubs whose angle rides the sway
                  // delta to the neighbours — stubs are attached to the
                  // ring, so variable row heights never break the track.
                  const sway = pathSway(i);
                  const dy = PATH_ROW_PITCH_PX;
                  // PATH-STUB-DIR-001: the DOWN stub must point AT the next ring.
                  // The old sign mirrored the x-component: CSS rotate(θ) sends the
                  // down stub's far end to (cx − L·sinθ, ·), so a positive atan2
                  // toward a right-leaning neighbour rotated it LEFT — stray dashed
                  // branches off the checkmarks, the owner's phone complaint.
                  const downDeg =
                    i + 1 < visibleNodes.length
                      ? (Math.atan2(sway - pathSway(i + 1), dy) * 180) / Math.PI
                      : 0;
                  // PATH-CONNECT-PILL-001: the UP stub must point AT the
                  // previous ring. The old sign mirrored the x-component,
                  // so the up stubs leaned away from their neighbour — the
                  // owner's "stray stub / none of the lines connect".
                  const upDeg =
                    i > 0 ? (Math.atan2(pathSway(i - 1) - sway, dy) * 180) / Math.PI : 0;
                  const style = {
                    "--path-fill": String(fill),
                    "--path-sway": `${sway}px`,
                    "--path-conn-down": `${downDeg}deg`,
                    "--path-conn-up": `${upDeg}deg`,
                    // PATH-FEEL-MOTION-001: the entrance cascade index
                    // (CSS caps the stagger at 10 rows).
                    "--path-i": String(i),
                  } as CSSProperties;
                  // PATH-LOCK-ORDER-001: the FIRST node to carry a given
                  // unlock sentence renders it; locked siblings sharing the
                  // same gate stay quiet. Check-then-register in rows'
                  // display order — rows map top to bottom.
                  const showHint =
                    state === "locked" &&
                    Boolean(n.unlock_hint) &&
                    !hintsShown.has(n.unlock_hint as string);
                  if (n.unlock_hint) hintsShown.add(n.unlock_hint);
                  return (
                    <li
                      key={n.unit_id}
                      data-unit={n.unit_id}
                      className={`path-node path-node--${state}${
                        pressedUnit === n.unit_id ? " path-node--pressed" : ""
                      }`}
                      data-testid={`path-node-${n.unit_id}`}
                      data-state={state}
                      data-kind={n.kind}
                      style={style}
                      onPointerDown={() => setPressedUnit(n.unit_id)}
                      onPointerUp={() => setPressedUnit((p) => (p === n.unit_id ? null : p))}
                      onPointerLeave={() => setPressedUnit((p) => (p === n.unit_id ? null : p))}
                      onPointerCancel={() => setPressedUnit((p) => (p === n.unit_id ? null : p))}
                    >
                      <span
                        className={`path-node-ring path-node-ring--${state}`}
                        data-testid={`path-ring-${n.unit_id}`}
                        data-fill={fill.toFixed(2)}
                        aria-hidden="true"
                      >
                        {/* PATH-CONNECT-PILL-001 (R4): the visible track gets
                            a head — a drawn flag cap on the first node of the
                            open band, so the learner sees where the road
                            STARTS instead of a mid-stream slice. */}
                        {i === 0 ? (
                          <span
                            className="path-node-head"
                            data-testid="path-head-cap"
                            aria-hidden="true"
                          >
                            <svg viewBox="0 0 16 16" className="path-node-head-glyph">
                              <path
                                d="M8 14.6V3.2"
                                fill="none"
                                strokeWidth="1.6"
                                stroke="currentColor"
                                strokeLinecap="round"
                              />
                              <path d="M8 1.6h6.4l-1.9 2.1 1.9 2.1H8z" fill="currentColor" />
                            </svg>
                          </span>
                        ) : null}
                        {i > 0 ? <span className="path-conn path-conn--up" /> : null}
                        {i + 1 < visibleNodes.length || laterUnits > 0 ? (
                          <span className="path-conn path-conn--down" />
                        ) : null}
                        <svg viewBox="0 0 44 44" className="path-node-dial">
                          <circle className="path-node-track" cx="22" cy="22" r="18" />
                          <circle
                            className="path-node-arc"
                            cx="22"
                            cy="22"
                            r="18"
                            pathLength={100}
                            strokeDasharray={`${Math.round(fill * 100)} ${100 - Math.round(fill * 100)}`}
                          />
                        </svg>
                        <span className="path-node-marker">
                          {state === "locked" ? (
                            <PathLockGlyph />
                          ) : state === "done" ? (
                            // The market's completion mark: the kind
                            // pictogram gives way to the check, exactly as
                            // Duolingo's star does — and the sr-only word
                            // below names it in words.
                            "✓"
                          ) : state === "review-due" ? (
                            <PathGlyph glyph="review" />
                          ) : typedLetter ? (
                            // PATH-CONNECT-PILL-001 (R5): the unit's own
                            // head letter — data-glyph keeps the
                            // PATH-NODE-TYPES-001 kind contract green.
                            <span
                              className="path-node-letter"
                              data-glyph={n.kind}
                              aria-hidden="true"
                            >
                              {typedLetter}
                            </span>
                          ) : (
                            // ready / current / in-progress: the KIND
                            // pictogram replaces the old •/○/◉ text dot.
                            <PathGlyph glyph={n.kind} />
                          )}
                        </span>
                      </span>
                      <span className="path-node-body">
                        {/* PATH-NODE-TYPES-001 (a11y floor): the glyph is
                            never the only signal — every node names its
                            kind to the screen reader, and a done unit
                            (plain or review-due: both ARE completed) names
                            its completion in words too. */}
                        <span className="sr-only">{PATH_KIND_NAMES[n.kind] ?? n.kind}</span>
                        {state === "done" || state === "review-due" ? (
                          <span className="sr-only">Completed</span>
                        ) : null}
                        <span className="path-node-title">{n.title}</span>
                        {n.unit_id === pinTarget ? (
                          // PATH-PIN-CONSISTENCY-001: the ONE pin marks
                          // where the learner is (in-progress or first
                          // not-done), regardless of which unit the plan
                          // currently offers.
                          <span className="path-node-pin" data-testid="path-pin">
                            You are here
                          </span>
                        ) : null}
                        {state === "in-progress" ? (
                          <span className="path-node-progress">
                            In progress ({n.refs_done}/{n.refs_total} learned)
                          </span>
                        ) : null}
                        {state === "review-due" ? (
                          <span
                            className="path-node-review"
                            data-testid={`path-review-${n.unit_id}`}
                          >
                            {/* REVIEW-COUNT-CONSISTENCY-001: unit-scoped chip
                                — due rows for THIS unit's refs only
                                (`due_count`), never Today's total. */}
                            Review due here ({n.due_count})
                          </span>
                        ) : null}
                        {n.unit_id === pinTarget && pillMode ? (
                          // TODAY-FIRSTSCREEN-001: THE start action, anchored
                          // to where the learner stands — one tap from
                          // app-open to the first question. The label keeps
                          // the plan CTA's exact words; the fallback names
                          // the only other startable thing for this unit.
                          <button
                            type="button"
                            className="path-node-start"
                            data-testid="path-start-pill"
                            data-mode={pillMode}
                            onClick={() =>
                              pillMode === "plan"
                                ? startPlan?.()
                                : pinSectionCap && onStartCapstone?.(pinSectionCap)
                            }
                          >
                            {pillMode === "plan"
                              ? (startPlanLabel ?? "Start today's plan")
                              : "Start section review"}
                          </button>
                        ) : null}
                        {n.kind === "capstone" && !n.locked && !n.done && onStartCapstone ? (
                          // UNIT-CAPSTONE-001: the checkpoint's own action
                          // — a real control (44px+ in CSS), never a
                          // celebration. Opening it starts the engine-built
                          // mixed-recall session.
                          <button
                            type="button"
                            className="path-node-capstone-start"
                            data-testid={`capstone-start-${n.unit_id}`}
                            onClick={() => onStartCapstone(n)}
                          >
                            {n.in_progress
                              ? "Run the section review again"
                              : "Start section review"}
                          </button>
                        ) : null}
                        {n.kind === "capstone" && n.done ? (
                          <span
                            className="path-node-caption"
                            data-testid={`capstone-recorded-${n.unit_id}`}
                          >
                            Section review recorded
                          </span>
                        ) : null}
                        {showHint ? (
                          <small className="path-node-hint" data-testid={`path-hint-${n.unit_id}`}>
                            {n.unlock_hint}
                          </small>
                        ) : null}
                      </span>
                    </li>
                  );
                })}
              </ol>
            ) : null}
            {laterUnits > 0 ? (
              // FIX-M1-PATH-VIS-001 (D-003): the counted band group. Count
              // and band name only — a future unit's title never renders
              // before its band is within reach, so the far catalog stops
              // being the learner's screen. Tapping it is the learner's own
              // choice to look ahead, and it stays open for the visit.
              // FIX-M1-PATH-VIS-2 (S-D2): on a CLOSED band the tail only
              // renders once the band itself is open, so the tap must open
              // the band too — the old expandedTails-only tap unmounted the
              // control and added zero rows (the learner's lookahead tap
              // deleted its own affordance and showed nothing).
              <button
                type="button"
                className="path-later-units"
                data-testid={`path-later-units-${s.band}`}
                data-hidden={String(laterUnits)}
                aria-expanded="false"
                onClick={() => {
                  setExpandedTails((prev) => {
                    const next = new Set(prev);
                    next.add(s.band);
                    return next;
                  });
                  if (!isOpen) {
                    // Same shape as the header toggle opening a band: the
                    // accordion moves to the tapped band, tail expanded.
                    setClosingBand(null);
                    setBandOverride(s.band);
                  }
                }}
              >
                {`+ ${laterUnits} later ${laterUnits === 1 ? "unit" : "units"} in ${header.friendly ?? header.label}`}
              </button>
            ) : null}
          </div>
        );
      })}
    </section>
  );
}
