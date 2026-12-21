/**
 * UX-002 home + progress views. Presentational: the plan comes from the
 * scheduler-backed planner (due reviews, weak skills, progression), and
 * every item carries the engine's own `kind` so Home can introduce new
 * material before maintenance without deriving anything itself
 * (docs/adr/0020-derived-guidance.md). Never a trivial queue, and no
 * streak/attendance surface anywhere (ADR-0002).
 */

import { PackText } from "@openlang/ui";
import { EmptyState } from "./empty-state";
import { bandHeader, STATE_LABELS, type GoalCard } from "./goal-map";
import {
  offerLabel,
  PathView,
  type CapstoneResult,
  type NextOffer,
  type UnitPathNode,
} from "./path-view";

/**
 * SPLIT-REACT-SURFACES-001 phase 1 (review §5): the path-view and
 * goal-map concepts moved to ./path-view and ./goal-map; these
 * re-exports keep every existing `./home` import site unchanged (the
 * app/primitives compatibility pattern — the moved bodies are
 * byte-identical; proof runner in state/evidence/SPLIT-REACT-SURFACES-001/).
 */
export { bandHeader, GoalMap } from "./goal-map";
export type { GoalCard, GoalDimension, GoalPrereq } from "./goal-map";
export {
  PATH_FUTURE_WINDOW,
  PATH_KIND_NAMES,
  PATH_ROW_PITCH_PX,
  PATH_SWAY_AMP_PX,
  PathView,
  offerLabel,
  pathNodeState,
  pathSections,
  pathSway,
  pathTailCutoff,
  pathTypedLetterGlyph,
} from "./path-view";
export type { CapstoneResult, NextOffer, UnitPathNode } from "./path-view";

export interface PlannedItem {
  item_id: string;
  content_id: string;
  modality: string;
  reason: "due-review" | "saved-review" | "weak-skill" | "progression" | "capstone";
  /** K-66: the engine's own classification of why this item is here —
   * `review` keeps something alive, `introduction` is material the
   * learner has never met. Derived from `reason` on the Rust side
   * (ADR-0020 §1); the UI never re-derives it. */
  kind: "review" | "introduction";
  est_seconds: number;
  surface?: string | null;
  gloss?: string | null;
}

export interface SessionPlan {
  items: PlannedItem[];
  total_seconds: number;
  budget_minutes: number;
  seed: number;
  planner_version: string;
}

/**
 * K-66: the next reachable goal of the active pack's own goal map — the
 * lowest-band entry that is not `locked` (ADR-0020 §1). Null when the
 * active pack declares no goal map: Home then abstains instead of
 * inventing a goal. Every string here is the pack's own display text.
 */
export interface NextGoalView {
  pack_id: string;
  goal_id: string;
  description: string;
  band: string | null;
}

/**
 * K-66: one step of the first-run guidance, from the `first_run_steps`
 * command. Labels are pack display strings only — the engine never
 * names a script or writes an example (ADR-0021 rule 4). The engine
 * returns at most three. TODAY-SLIM-001: Today no longer renders a
 * first-run section — the path owns "what next" — but the wire type
 * stays: the onboarding walkthrough still consumes the command.
 */
export interface FirstRunStep {
  kind: "introduction" | "review" | "practice";
  label: string;
  content_id: string | null;
  goal_id: string | null;
}

/**
 * One bounded session over the plan. Presentational contract only: App owns
 * the loop, Home renders what it is told. `total` is fixed when the session
 * begins, so "N of M" stays honest even when the plan refreshes underneath.
 */
export type SessionStatus = "running" | "paused";

export interface SessionView {
  status: SessionStatus;
  total: number;
  done: number;
  /** Planned activities this build cannot run; never counted as done. */
  notRunnable: number;
  /// SESSION-CHROME-001: the engine's own estimate (summed `est_seconds`
  /// over the items still to work, including the open one). Null means the
  /// estimate is unavailable and the chrome shows no time figure.
  remainingSeconds?: number | null;
}

export interface SessionOutcomeView {
  done: number;
  total: number;
  reason: "finished" | "stopped";
  notRunnable: number;
  /// SESSION-CHROME-001 (U3): whole minutes actually spent in the session,
  /// measured from wall time — not an estimate. Null when nothing ran.
  minutes?: number | null;
  /// Pack surfaces (word/phrase forms) the session put in front of the
  /// learner, in the order they were shown. Presentation only: seeing a
  /// form is not evidence of knowing it.
  forms?: string[];
}

export const BUDGET_PRESETS = [5, 10, 20, 30];

/**
 * SESSION-TIMER-001 (owner dogfood 2026-11-21): a session's price must
 * never read as "0 minutes" at the start — that reads as expired. An
 * unpriceable plan (no seconds known) gets NO time figure rather than a
 * fabricated one; a plan the engine prices under half a minute says
 * "under a minute"; anything else rounds to whole minutes.
 */
export function planMinutesLabel(totalSeconds: number): string | null {
  if (totalSeconds <= 0) return null;
  if (totalSeconds < 30) return "under a minute";
  const minutes = Math.round(totalSeconds / 60);
  return minutes === 1 ? "about 1 minute" : `about ${minutes} minutes`;
}

/**
 * TODAY-SLIM-001: REASON_LABELS / KIND_LABELS / PLAN_KIND_ORDER /
 * FIRST_RUN_MAX retired with the Today plan-card stack and first-run
 * section. The engine still labels plan reasons where a runner card
 * shows them; Home renders none.
 */

/**
 * SESSION-CHROME-001: the end-of-session summary lists the forms the
 * session surfaced. Long sessions are capped so the card stays a card;
 * the cap is stated honestly rather than the list silently truncating.
 */
const FORMS_CAP = 12;

export function summarizeForms(forms: string[]): string {
  const head = forms.slice(0, FORMS_CAP).join(", ");
  return forms.length > FORMS_CAP ? `${head}, … (${forms.length} in all)` : head;
}

/**
 * D2: every modality the engine has a typed practice runner for must be
 * startable from the plan list, or the training the plan schedules is
 * unreachable. Keep in step with the `matches!` guard in `practice_build`
 * (apps/desktop/src-tauri/src/lib.rs); the verb is what the learner will
 * actually do, so the button says so instead of a generic "Start".
 */
export const RUNNABLE_MODALITIES: Record<string, string> = {
  "recall-meaning": "Recall",
  "comprehension-listening": "Listen",
  "phonological-discrimination": "Hear the difference",
  "orthography-recognition": "Recognize the script",
  "production-writing": "Write it",
  "orthographic-encoding": "Type what you hear",
  // RU-MODALITY-PRACTICE-001: mirrors the gate's speaking pass — the
  // guided-speaking runner is startable, but formative only: its card
  // offers speak-along, never a score, submit, or mastery.
  "production-speaking": "Say it aloud",
};

/**
 * UI-HYGIENE-001 (market audit U2): engine dimension names are
 * implementation vocabulary; every learner-facing surface shows a human
 * label. An unrecognised dimension is still readable — the kebab is
 * spaced out rather than shown as a token, so a pack can never put raw
 * jargon on screen by naming a modality we have not met.
 */
const MODALITY_LABELS: Record<string, string> = {
  ...RUNNABLE_MODALITIES,
  "comprehension-reading": "Reading",
  "recall-form": "Recall the form",
  listening: "Listening",
  speaking: "Speaking",
  reading: "Reading",
  writing: "Writing",
  interaction: "Interaction",
};

export function modalityLabel(modality: string): string {
  return MODALITY_LABELS[modality.trim().toLowerCase()] ?? modality.replace(/[-_]/g, " ");
}

/**
 * UI-HYGIENE-001: content ids (pack/lexicon tokens) must not render raw.
 * When the engine could not resolve a human label, the token's own name
 * segment is shown spaced out — a readable word, never the id.
 */
const TOKEN_NOISE_SEGMENTS = new Set([
  "lex",
  "gram",
  "grammar",
  "orth",
  "kana",
  "hira",
  "kata",
  "kanji",
  "demo",
  "vocab",
  "phon",
  "morph",
  "cur",
  "scene",
  "story",
]);

function humanizeToken(id: string): string {
  const segments = id.split(/[.:#/]+/).filter(Boolean);
  const named = segments.filter(
    (s) => !TOKEN_NOISE_SEGMENTS.has(s.toLowerCase()) && !/^[a-z]{2}$/.test(s),
  );
  const word = (named.length > 0 ? named[named.length - 1] : segments.pop()) ?? id;
  return word.replace(/[-_]/g, " ").replace(/^./, (c) => c.toUpperCase());
}

export interface WorldMissing {
  /// Raw content id of the driving item. It stays a lookup target for the
  /// word/goal card; it is never rendered inline (U14 acceptance 2).
  target: string;
  modality: string;
  /// The pack's human label when the engine resolved one; null falls back
  /// to the readable token segment — never the raw id.
  label: string | null;
}

export interface WorldEnvironment {
  id: string;
  display_name: string;
  unlocked: boolean;
  missing: WorldMissing[];
}

/// PACK-UPDATE-UX-001: an installed pack the pack catalogue lists at a different
/// version. Built in App.tsx from the same `catalog_packs` read the Settings
/// panel renders, so Home, the hub and Settings cannot disagree about whether an
/// update exists. Both versions are carried because the app may itself be
/// packaged against an older reference pack than the catalogue lists.
export interface PackUpdate {
  pack_id: string;
  display_name: string;
  installed_version: string;
  available_version: string;
}

export interface HomeProps {
  displayName: string;
  plan: SessionPlan;
  activeBudget: number;
  onBudget(minutes: number): void;
  /// TODAY-SLIM-001 (PATH/APP-REVIEW-2026-11-29): the "Places you can go"
  /// wall and the Worlds meter are removed from Today — locked rows with
  /// "grows with:" strings restated gating the path already shows. The
  /// WorldEnvironment wire type stays for the world screen's own read.
  /// TODAY-SLIM-001: the per-activity "Or do one activity on its own" list
  /// is GONE — the path's frontier pill is the single start affordance — so
  /// Home no longer takes a per-item start handler.
  /// UNIT-CAPSTONE-001: open the section review behind a capstone node,
  /// and the facts of the review that just finished (rendered once).
  onStartCapstone?(node: UnitPathNode): void;
  capstoneResult?: CapstoneResult | null;
  /// DISCLOSURE-RELOCATION-001 (owner 2026-11-29): Today no longer names the
  /// pack with its posture statement — the AI-generated disclosure lives at
  /// setup, README, and Settings, never as a standing badge. The prop stays
  /// as the settled-pack signal: null while no pack is active or its claims
  /// have not loaded, and the accumulation meters abstain while it is null.
  activePack?: { name: string } | null;
  /// Owner 2026-10-12: the profile genuinely has no language chosen yet —
  /// the wizard's "Skip for now" path. Home then names the gap and points at
  /// the one control that fixes it, instead of showing an empty plan under a
  /// "what to practice now" heading that promises nothing.
  noPack?: boolean;
  /// Sweep finding 19 (2026-10-26): the active-pack read FAILED, so the app
  /// does not know whether a pack is active. Home attributes the failure
  /// instead of claiming "no language is set" — an unknown is not a none.
  packsUnknown?: boolean;
  /// HOME-FLASH-001: the active-pack read is in flight. Home renders the
  /// neutral state — no pack-absent warning, no pack notice — until that
  /// read settles into one of the three states below.
  packsPending?: boolean;
  /// ACCUMULATION-METERS-001 (U11): "My Words" meter — the count of forms
  /// in the learner's kept-words list (mine_list), exactly what the My Words
  /// surface shows; never a superset. Null while that read is pending or the
  /// list is unavailable: the meter abstains, it never shows a stale count.
  /// TODAY-SLIM-001: it now rides inside the single Today status line.
  /// UX-MYWORDS-METER-DAY0-001: a zero count also abstains — "0 forms
  /// confirmed" on day one announces an empty thing (the same zero-is-noise
  /// posture as the silent zero-days clause below and the retired Worlds
  /// meter, TODAY-SLIM-001).
  myWordsCount?: number | null;
  /// TODAY-SLIM-001: the Worlds meter is gone from Today ("0 of 7 unlocked"
  /// on day 1 is zero signal — the bands ARE the progression meter).
  /// WARM-MOMENTS-001: the gentle-facts read (days active, units done) —
  /// Today's single status line carries the honest day-count clause; null
  /// abstains, and zero days renders no clause rather than a fake-zero one.
  facts?: LearningFacts | null;
  onChooseLanguage?(): void;
  /// EMPTY-STATES-001: the no-due empty state's affordance — jump to the
  /// self-directed practice hub. Absent renders no affordance.
  onExplore?(): void;
  /// PACK-UPDATE-UX-001: stale packs on this device. Empty means the engine and
  /// the catalogue agree on every version, and Home then says nothing about
  /// versions at all.
  updates?: PackUpdate[];
  /// K-66: the next reachable goal from the active pack's goal map, as
  /// `home_state` reports it. `undefined` while that call has not
  /// answered; `null` when the pack declares no goal map — Home then
  /// says so plainly rather than inventing a goal (ADR-0020 §4).
  nextGoal?: NextGoalView | null;
  /// TODAY-SLIM-001: `first_run_steps` no longer has a Today surface — the
  /// path owns "what next". The onboarding walkthrough still reads the
  /// command through App; the FirstRunStep wire type stays for it.
  /// One begin action for the whole plan; the path's frontier pill runs
  /// the same session when a path renders.
  onStartSession?(): void;
  session?: SessionView | null;
  sessionOutcome?: SessionOutcomeView | null;
  onPauseSession?(): void;
  onResumeSession?(): void;
  onStopSession?(): void;
  onDismissSessionSummary?(): void;
  /// U02: a language change clears the pack-scoped displays before the new
  /// pack re-answers; Home says so while that settles instead of showing a
  /// plan that belongs to the language being left.
  packSwitching?: boolean;
  pathNodes?: UnitPathNode[];
  /// PATH-WHATSNEXT-001: the single current offer from `current_offer` —
  /// the Today strip's line + review-due chip and the after-session card's
  /// answer. Undefined while loading, null when the engine abstains.
  nextOffer?: NextOffer | null;
}

export function Home(p: HomeProps) {
  // TODAY-FIRSTSCREEN-001: when the path renders, the ONE plan CTA is the
  // pill on the frontier pin (moved there by PathView, exact same label) —
  // the mid-page begin block must not stand beside it. Without a declared
  // path, Home keeps its own begin block exactly where it was.
  const hasPath = (p.pathNodes?.length ?? 0) > 0;
  // `undefined` means home_state has not answered yet, and nothing is
  // claimed; `null` is the engine stating that the active pack declares
  // no goal map at all.
  const declaredGoal = p.nextGoal ?? null;
  const goalBand = declaredGoal?.band ? bandHeader(declaredGoal.band) : null;
  // ACCUMULATION-METERS-001 (U11) honesty rules survive TODAY-SLIM-001 for
  // the one meter that stays: it renders only on the settled pack state
  // (activePack && !packsPending), and abstains on its own unsettled read —
  // a pending counter never renders from stale pre-settle state
  // (the HOME-FLASH-001 / FIX-HOME-POSTURE-PENDING-001 pattern).
  const metersVisible = Boolean(p.activePack) && !p.packsPending && !p.noPack && !p.packsUnknown;
  // UX-MYWORDS-METER-DAY0-001: zero abstains too. "0 forms confirmed" on a
  // brand-new profile announces an empty thing — the same zero-is-noise
  // posture that retired the Worlds meter ("0 of 7 unlocked" on day 1,
  // TODAY-SLIM-001) and keeps the day-count clause silent at zero days
  // (WARM-MOMENTS-001). Zero maps to the same null as the unsettled read:
  // the whole meter span hides, per clause, exactly like pending does.
  const meterMyWords =
    metersVisible && p.myWordsCount != null && p.myWordsCount > 0 ? p.myWordsCount : null;
  // The learner-visible text is computed as one JS string (the streakClause
  // style), not an inline JSX ternary: JSX text whitespace on this file is
  // formatter-reflow-fragile (UX-RUNON-NEXTGOAL-001) and a glued "1forms"
  // class of defect must not be reintroducible. Noun agrees with count —
  // "1 form confirmed"; the ACCUMULATION-METERS-001 plural phrase "forms
  // confirmed" stays verbatim above one.
  const meterMyWordsText =
    meterMyWords === null
      ? null
      : `${meterMyWords} ${meterMyWords === 1 ? "form" : "forms"} confirmed`;
  // TODAY-SLIM-001: TODAY is the path. Above the path there is at most one
  // compact status line: the daily goal (the budget the plan is priced at,
  // with its own preset buttons riding the line) and the gentle day-count
  // clause (WARM-MOMENTS-001 voice — memory, never pressure; zero days
  // renders no clause rather than a fake zero). The Worlds meter and the
  // "Places you can go" wall are gone: the band ladder on the path IS the
  // progression meter. "Reviews waiting" rides the same line, numberless
  // (REVIEW-COUNT-CONSISTENCY-001 posture).
  const streakClause =
    p.facts && p.facts.days_active > 0
      ? `${p.facts.days_active} ${p.facts.days_active === 1 ? "day" : "days"} with learning so far`
      : null;
  const reviewsWaiting = (p.nextOffer?.total_due ?? 0) > 0;
  return (
    <section aria-label="Practice">
      <h1>Hi {p.displayName}</h1>
      {p.packSwitching ? (
        <p className="notice" role="status">
          Switching languages — the plan, goal and path below update as the new pack answers.
        </p>
      ) : null}
      {p.noPack || p.packsUnknown ? null : <p className="prompt">What to practice now</p>}
      {/* DISCLOSURE-RELOCATION-001 (owner 2026-11-29): the always-on pack
          posture line is removed from Today. The disclosure is stated once
          at setup and durably in Settings; Today claims nothing about the
          pack's review posture. */}
      {p.packsUnknown ? (
        <p className="notice" role="status">
          The app could not read which language pack this profile uses, so it cannot say what to
          practice. Nothing was changed — this is a failed read, not a missing language.{" "}
          {p.onChooseLanguage ? (
            <button type="button" className="btn btn--quiet" onClick={p.onChooseLanguage}>
              Check Language packs
            </button>
          ) : null}
        </p>
      ) : p.packsPending ? null : p.noPack ? (
        <EmptyState
          glyph="compass"
          title="No language is set for this profile yet."
          copy="So there is nothing to practice from — choose a language pack first, and the plan, goal and places below build from it."
          actionLabel="Choose a language"
          onAction={p.onChooseLanguage}
          dataTestId="no-pack-empty"
        />
      ) : null}
      {(p.updates ?? []).length > 0 ? (
        <div className="notice pack-updates" role="status">
          {(p.updates ?? []).map((u) => (
            <p key={u.pack_id} className="pack-version">
              <PackText tag="strong">{u.display_name}</PackText> version {u.installed_version} is on
              this device. The pack catalogue lists version {u.available_version}.
            </p>
          ))}
          {p.onChooseLanguage ? (
            <button type="button" className="btn btn--quiet" onClick={p.onChooseLanguage}>
              Review pack updates
            </button>
          ) : null}
        </div>
      ) : null}
      {/* TODAY-SLIM-001: the "Where to begin" first-run section is removed —
          it restated the first plan items the path shows at its frontier.
          In its place, ONE compact status line above the path. */}
      {p.noPack ? null : (
        <div className="today-status" role="group" aria-label="Today" data-testid="today-status">
          <div role="group" aria-label="Time budget" className="seg">
            {BUDGET_PRESETS.map((m) => (
              <button
                key={m}
                type="button"
                className="seg-btn"
                aria-pressed={p.activeBudget === m}
                onClick={() => p.onBudget(m)}
              >
                {m} min
              </button>
            ))}
          </div>
          {meterMyWordsText !== null ? (
            <span className="accumulation-meter" data-testid="meter-my-words">
              <small>My Words</small> {meterMyWordsText}
            </span>
          ) : null}
          {streakClause ? (
            <span className="today-status-fact" data-testid="today-status-fact">
              {streakClause}
            </span>
          ) : null}
          {reviewsWaiting ? (
            // REVIEW-COUNT-CONSISTENCY-001: numberless on purpose — the
            // scheduler's due-row sum over finished path units is a second
            // total that legitimately disagrees with today's plan count.
            // (TODAY-SLIM-001 superseded the plan strip that used to carry
            // the one visible review number; the activity rows that made it
            // learner-checkable are gone, so the number retired with them —
            // only unit-scoped path chips name counts now.)
            <span className="review-due-chip" data-testid="review-due-chip">
              Reviews waiting
            </span>
          ) : null}
        </div>
      )}
      {p.sessionOutcome ? (
        <section aria-label="Session summary" className="session-summary">
          <p role="status">
            {p.sessionOutcome.reason === "stopped"
              ? `Session stopped after ${p.sessionOutcome.done} of ${p.sessionOutcome.total} activities.`
              : `Session finished — ${p.sessionOutcome.done} of ${p.sessionOutcome.total} activities.`}
          </p>
          <p className="meta">
            {p.sessionOutcome.reason === "stopped"
              ? "What you finished is saved. The rest is still on your plan."
              : "Everything the session could run, it ran."}
            {p.sessionOutcome.notRunnable > 0
              ? ` ${p.sessionOutcome.notRunnable} planned activity has no practice screen in this build yet.`
              : ""}
          </p>
          {p.sessionOutcome.minutes != null ? (
            <p className="meta session-time">
              {p.sessionOutcome.minutes < 1
                ? "Under a minute on the activities."
                : `About ${p.sessionOutcome.minutes} minutes on the activities.`}
            </p>
          ) : null}
          {p.nextOffer ? (
            <p className="next-offer next-offer--outcome" data-testid="next-offer-card">
              {offerLabel(p.nextOffer)}
            </p>
          ) : null}
          {(p.sessionOutcome.forms ?? []).length > 0 ? (
            <p className="meta session-forms">
              Forms you saw: {summarizeForms(p.sessionOutcome.forms!)}
            </p>
          ) : null}
          {p.onDismissSessionSummary ? (
            <div className="btn-row">
              <button type="button" className="btn btn--quiet" onClick={p.onDismissSessionSummary}>
                Back to the plan
              </button>
            </div>
          ) : null}
        </section>
      ) : p.session ? (
        <section aria-label="Today's session" className="session-panel">
          <p role="status">
            {p.session.status === "running"
              ? `Session in progress — ${p.session.done} of ${p.session.total} done.`
              : `Session paused — ${p.session.total - p.session.done} left to do.`}
          </p>
          <div className="btn-row">
            {p.onResumeSession ? (
              <button type="button" className="btn btn--primary" onClick={p.onResumeSession}>
                {p.session.status === "running" ? "Go back to it" : "Resume session"}
              </button>
            ) : null}
            {p.onStopSession ? (
              <button type="button" className="btn btn--quiet" onClick={p.onStopSession}>
                Stop session
              </button>
            ) : null}
          </div>
        </section>
      ) : p.plan.items.length > 0 && p.onStartSession && !hasPath ? (
        <div className="session-begin">
          <button
            type="button"
            className="btn btn--primary"
            data-session-begin
            onClick={p.onStartSession}
          >
            Start today&apos;s plan — {p.plan.items.length} activities
            {planMinutesLabel(p.plan.total_seconds)
              ? `, ${planMinutesLabel(p.plan.total_seconds)}`
              : ""}
          </button>
          <p className="meta">
            One activity at a time. You can stop at any point: what you finish is saved, and the
            rest stays on your plan.
          </p>
        </div>
      ) : null}
      {/* TODAY-SLIM-001: the "Or do one activity on its own" list and its
          introduction/review plan groups are removed — every row restated
          the frontier the path already pins, and the separate per-activity
          buttons were the second start affordance the market path pattern
          abandons (blog.duolingo.com/new-duolingo-home-screen-design:
          practice consolidated INTO the path). The one start affordance is
          the frontier pill; the no-due empty state below still names the
          self-directed hub for anything off-plan. */}
      {p.plan.items.length === 0 && !p.noPack ? (
        <EmptyState
          glyph="sprout"
          title="Nothing is due right now."
          copy="Come back when reviews are due, or explore new material."
          actionLabel="Open practice modes"
          onAction={p.onExplore}
          dataTestId="no-due-empty"
        />
      ) : null}
      {p.pathNodes && p.pathNodes.length > 0 ? (
        <PathView
          nodes={p.pathNodes}
          scrollToUnit={p.sessionOutcome && p.nextOffer ? p.nextOffer.unit_id : null}
          nextOffer={p.nextOffer ?? null}
          onStartCapstone={p.onStartCapstone}
          capstoneResult={p.capstoneResult ?? null}
          startPlan={p.plan.items.length > 0 ? p.onStartSession : undefined}
          startPlanLabel={
            p.plan.items.length > 0
              ? // PATH-CONNECT-PILL-001 (R2): the pill is a one-line overlay
                // on the pinned row now — the scope stays in its label, but
                // in the short capsule form ("Start · 6 activities · ~5 min").
                `Start · ${p.plan.items.length} activities${
                  p.plan.total_seconds > 0
                    ? ` · ~${Math.max(1, Math.round(p.plan.total_seconds / 60))} min`
                    : ""
                }`
              : undefined
          }
        />
      ) : null}
      {/* TODAY-SLIM-001: the honest exit note rides directly under the path
          (journey e: scope + exit is ONE contract — the pill on the
          frontier carries the scope, this line keeps the exit promise).
          It used to sit where the plan stack sat; TODAY-SLIM's rule is
          nothing but the one status line above the path, so the note moved
          below it, never deleted. */}
      {p.pathNodes && p.pathNodes.length > 0 && p.plan.items.length > 0 && p.onStartSession ? (
        <p className="meta session-begin-note">
          One activity at a time. You can stop at any point: what you finish is saved, and the rest
          stays on your plan.
        </p>
      ) : null}
      {p.nextGoal === undefined ? null : p.nextGoal === null ? (
        <EmptyState
          glyph="path"
          title="This pack declares no learning path yet."
          copy="Choose a language pack under Settings → Language packs."
          actionLabel="Choose a pack"
          onAction={p.onChooseLanguage}
          dataTestId="path-empty"
        />
      ) : (
        <p className="meta next-goal" data-goal={p.nextGoal.goal_id}>
          {/* UX-RUNON-NEXTGOAL-001: the {" "} after the strong is load-bearing.
              A plain newline there is a whitespace-only JSX child and is
              stripped entirely, gluing the gloss onto the description as a
              run-on sentence ("...stress mark.Getting started..."). */}
          Next up: <PackText tag="strong">{p.nextGoal.description}</PackText>{" "}
          {goalBand ? (
            <span className="meta band-gloss">
              {goalBand.label} — {goalBand.gloss}
            </span>
          ) : null}
        </p>
      )}
      {/* TODAY-SLIM-001: the "Places you can go" environments wall is
          removed — locked rows with "grows with:" strings restated, at
          lower density, what the path's locked nodes and unlock hints
          already say (PATH/APP-REVIEW-2026-11-29). World detail lives on
          the world screen; the WorldEnvironment wire type stays for it. */}
    </section>
  );
}

export interface ProgressRow {
  content_id: string;
  /// UI-HYGIENE-001: the human label the engine resolved for this content
  /// (the word itself) when it lives in the active pack's lexicon. Null
  /// when unresolvable; the table then shows the token's readable name
  /// segment, never the raw id.
  label?: string | null;
  dimension: string;
  state: string;
  confidence: number;
  needs_refresh: boolean;
}

/** WARM-MOMENTS-001 (ADR-0002 amendment, calm-but-warm): the gentle-facts
 * wire — durable counts from the engine (`learning_facts`), presented as
 * memory, never as debt. This surface may NEVER grow reset, penalty,
 * quota, or consecutive-day semantics: the day count is arithmetic over
 * recorded history and can only ever grow. */
export interface LearningFacts {
  days_active: number;
  units_done: number;
}

export function GentleFacts({ facts }: { facts: LearningFacts | null }) {
  // UI-HYGIENE-001 posture: no numbers, no page — never a fake zero tour.
  if (!facts) return null;
  const { days_active: days, units_done: units } = facts;
  return (
    <section aria-label="Your time here" className="gentle-facts" data-testid="gentle-facts">
      <h2>Your time here</h2>
      <p className="gentle-facts-line">
        {/* COPY-POLISH-001: each fact is one clause that never wraps
            mid-phrase at phone width ("0 units / completed"). */}
        <span className="gentle-fact">
          {`${days} ${days === 1 ? "day" : "days"} with learning so far`}
        </span>
        <span className="gentle-fact-sep" aria-hidden="true">
          ·
        </span>
        <span className="gentle-fact">
          {`${units} ${units === 1 ? "unit" : "units"} completed`}
        </span>
      </p>
      <p className="meta">
        <small>
          These are memories, not targets: nothing here resets, expires, or counts against you.
        </small>
      </p>
    </section>
  );
}
/**
 * FEEL-PROGRESS-001: placement verdicts used to land as bare prose ("Placement
 * complete: X of Y correct."). They now land in a calm what-you-know band —
 * instrument voice, not a report card and never a celebration (ADR-0002; the
 * one sanctioned warm moment lives with WARM-MOMENTS on the capstone). The
 * zero-hit variant stays honest: it confirms nothing and promises nothing was
 * taken away.
 */
export function PlacementResultBand({ hits, total }: { hits: number; total: number }) {
  return (
    <section className="know-band" data-testid="know-band" aria-label="What you know">
      <span className="know-band-eyebrow">what you know</span>
      {hits > 0 ? (
        <p className="know-band-count">
          {hits} of {total} quick checks matched what you already know
        </p>
      ) : (
        <p className="know-band-count">
          No foundations were confirmed this time — everything stays on the path.
        </p>
      )}
      <p className="meta">
        <small>
          {hits > 0
            ? "Known foundations unlock in Practice automatically."
            : "Nothing was taken away — the path keeps everything."}
        </small>
      </p>
    </section>
  );
}

/**
 * Progress answers three questions before it shows any numbers: what the
 * learner can do now, what changed, and what to do next. Every line is derived
 * from what the engine already reports — the pack's own goal text, the
 * per-modality capability states, and the scheduler's own `needs_refresh` flag
 * — and the panel abstains rather than inventing a narrative the engine cannot
 * support (ADR-0020 §1). Ids, confidence, and mastery labels stay below it, as
 * detail.
 */
const CAN_DO_STATES = ["independent", "supported"];

export function CanDoSummary(p: {
  goals: GoalCard[];
  rows: ProgressRow[];
  nextGoal?: NextGoalView | null;
}) {
  const canDo = p.goals
    .map((g) => ({
      goal: g,
      modalities: g.dimensions
        .filter((d) => CAN_DO_STATES.includes(d.best_state))
        .map((d) => RUNNABLE_MODALITIES[d.modality] ?? d.modality),
    }))
    .filter((entry) => entry.modalities.length > 0);
  const fading = p.rows.filter((row) => row.needs_refresh);
  return (
    <section aria-label="What you can do now" className="cando">
      <h1>What you can do now</h1>
      {canDo.length === 0 ? (
        <p className="empty">
          Nothing has been used well enough yet for this app to say you can do it. That claim comes
          from practice, not from time spent here.
        </p>
      ) : (
        <ul className="cando-list">
          {canDo.map(({ goal, modalities }) => (
            <li key={goal.id} data-goal={goal.id}>
              <PackText tag="strong">{goal.description}</PackText>
              <span className="meta">
                {" "}
                used in practice: {modalities.map(modalityLabel).join(", ")}
              </span>
            </li>
          ))}
        </ul>
      )}
      <h2>What changed</h2>
      {fading.length === 0 ? (
        <p className="meta">Nothing you have learned is close to being forgotten.</p>
      ) : (
        <p className="meta">
          {fading.length} {fading.length === 1 ? "skill is" : "skills are"} getting old — the
          scheduler wants them reviewed before they fade.
        </p>
      )}
      <p className="meta">
        <small>
          This is what your recorded practice shows today. It is not a verdict — what you can do
          comes from the practice itself, and the counts here are a rough memory estimate, not a
          measurement.
        </small>
      </p>
      <h2>What to do next</h2>
      {p.nextGoal === undefined ? null : p.nextGoal === null ? (
        <p className="meta">
          This pack declares no learning path yet, so there is no next step to name. Choose one
          under Settings → Language packs.
        </p>
      ) : (
        <p className="meta next-goal" data-goal={p.nextGoal.goal_id}>
          Next up: <PackText tag="strong">{p.nextGoal.description}</PackText> — the plan names the
          activities that lead there.
        </p>
      )}
    </section>
  );
}

export function ProgressView({ rows }: { rows: ProgressRow[] }) {
  const byContent = new Map<string, ProgressRow[]>();
  for (const row of rows) {
    const list = byContent.get(row.content_id) ?? [];
    list.push(row);
    byContent.set(row.content_id, list);
  }
  return (
    <section aria-label="Progress">
      <h2>Recorded detail</h2>
      <p>
        The numbers behind those answers: what you practiced, which skill it trains, the state on
        record, and how sure the record is. Each skill grows independently — reading does not imply
        speaking.
      </p>
      {rows.length === 0 ? (
        <p className="empty">No evidence yet. Practice to see capability differences here.</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>What you practiced</th>
                <th>Skill</th>
                <th>State</th>
                <th>Confidence</th>
              </tr>
            </thead>
            <tbody>
              {[...byContent.entries()].map(([content, list]) =>
                list.map((row) => (
                  <tr key={`${content}#${row.dimension}`}>
                    <td>
                      <strong>{row.label ?? humanizeToken(row.content_id)}</strong>
                    </td>
                    <td>{modalityLabel(row.dimension)}</td>
                    <td>
                      {STATE_LABELS[row.state] ?? row.state}{" "}
                      {row.needs_refresh ? <span className="badge">needs refresh</span> : null}
                    </td>
                    <td>{Math.round(row.confidence * 100)}%</td>
                  </tr>
                )),
              )}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
