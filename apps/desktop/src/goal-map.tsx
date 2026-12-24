/**
 * The pack's goal map (K-40/K-47 family): goal/band/dimension wire types,
 * the band header glossary and the GoalMap view. Carved out of home.tsx by
 * SPLIT-REACT-SURFACES-001 phase 1 (review §5): zero behavior change — same
 * code, same semantics, relocated; home.tsx re-exports every previously
 * exported symbol. The former goal-map/home import cycle (modalityLabel)
 * was removed by ARCH-HOTSPOT-2026-12-24: modalityLabel is imported from
 * ./modality-labels, a zero-import leaf module.
 */
import { DimProgress } from "./dim-progress";
import { modalityLabel } from "./modality-labels";

export interface GoalDimension {
  modality: string;
  state: string;
  concepts_total: number;
  concepts_seen: number;
  exemplar: string | null;
  best_state: string;
  /// PROGRESS-STATS-001 (U14): 0-100 of the modality gate, derived by the
  /// engine from the per-concept mastery ladder (mean of ladder weights,
  /// unseen concepts counting 0). An instrument, never a grade.
  progress_pct: number;
}

export interface GoalPrereq {
  target: string;
  dimension: string;
  required_state: string;
  strength: string;
  satisfied: boolean;
}

export interface GoalCard {
  pack_id: string;
  id: string;
  description: string;
  band: string | null;
  review_status: string | null;
  modalities: string[];
  assessed: boolean;
  locked: boolean;
  prerequisites: GoalPrereq[];
  dimensions: GoalDimension[];
}

export const STATE_LABELS: Record<string, string> = {
  unseen: "not started",
  introduced: "introduced",
  supported: "supported",
  independent: "independent",
  flexible: "flexible",
  retained: "retained",
};

/**
 * K-47: packs band goals with CEFR-style tokens (`A1`, `on-ramp`) because the
 * engine is data-driven (ADR-0002); the tokens themselves are framework
 * vocabulary, so the UI glosses them. The wording paraphrases the CEFR
 * Companion Volume (2020) global scale and reproduces no restricted descriptor
 * text. `on-ramp` is this project's pre-CEFR band and has no CEFR equivalent.
 * An unknown token renders verbatim with its own gloss: a pack must not be
 * able to hide a goal by using a band we have not met.
 *
 * No JLPT equivalence is claimed here — docs/14 forbids implying official JLPT
 * preparation. The JLPT links its own scores to CEFR bands (pass N5 -> A1,
 * pass N4 -> A2) for linguistic/reception skills only; that crosswalk and its
 * source live in docs/assessment/RELEASE_COVERAGE.yaml.
 */
export const BAND_HEADERS: Record<
  string,
  { label: string; gloss: string; friendly?: string; cefr?: string }
> = {
  "on-ramp": {
    label: "Getting started",
    gloss: "first words and routines, with support",
    cefr: "Pre-A1",
  },
  a1: {
    label: "A1",
    gloss: "familiar everyday expressions, very simple exchanges",
    friendly: "Beginner",
    cefr: "A1",
  },
  a2: {
    label: "A2",
    gloss: "familiar routines, everyday exchanges, simple past",
    friendly: "Elementary",
    cefr: "A2",
  },
  b1: {
    label: "B1",
    gloss: "most everyday situations, opinions, plans, experiences",
    friendly: "Intermediate",
    cefr: "B1",
  },
  b2: {
    label: "B2",
    gloss: "complex text, argument, fluent interaction",
    friendly: "Upper-intermediate",
    cefr: "B2",
  },
  c1: {
    label: "C1",
    gloss: "flexible, well-structured use of the language",
    friendly: "Advanced",
    cefr: "C1",
  },
  c2: { label: "C2", gloss: "precise, nuanced, near-native use", friendly: "Mastery", cefr: "C2" },
  other: { label: "Unlabeled", gloss: "this pack does not set levels for these goals" },
};

export function bandHeader(band: string): {
  label: string;
  gloss: string;
  friendly?: string;
  cefr?: string;
} {
  return (
    BAND_HEADERS[band.trim().toLowerCase()] ?? {
      label: band,
      gloss: `labeled “${band}” by this pack`,
    }
  );
}

/**
 * K-40: goal-level progress map. Goals, bands, prerequisites and
 * dimensions come from installed pack data only — never unit counts,
 * activity counts, dates, or streaks (ADR-0002).
 */
export function GoalMap({ goals }: { goals: GoalCard[] }) {
  const bands: string[] = [];
  for (const g of goals) {
    const b = g.band ?? "other";
    if (!bands.includes(b)) bands.push(b);
  }
  return (
    <section aria-label="Goal map">
      <h2>Capabilities you are building</h2>
      <p>
        <small>
          Each goal grows per modality from what you can actually do — reading does not imply
          speaking. Goals open as their prerequisites are met. Band names are reference levels, not
          certificates or exam claims.
        </small>
      </p>
      {goals.length === 0 ? (
        <p className="empty">
          No goals are available yet. Install a language pack to see its goal map.
        </p>
      ) : (
        bands.map((band) => {
          const header = bandHeader(band);
          const bandGoals = goals
            .filter((g) => (g.band ?? "other") === band)
            // K-79: open-before-locked within a band (stable, so the
            // pack's own order otherwise stands). Adjacency must never
            // imply a parent/child relation the pack data does not
            // declare — every viewer reads a flat list as a tree.
            .sort((a, b) => Number(a.locked) - Number(b.locked));
          // PROGRESS-DEPTH-001 (APP-REVIEW-2026-11-29 F4): a from-zero
          // learner's day-1 Progress was a 29 KB wall of "not started" —
          // every B1/B2 goal expanded with dim bars at zero and "Grows
          // with (0 of 3 met)" prose. Progressive disclosure by band: a
          // band expands only once ANY goal in it has been started (any
          // modality state past `unseen`, `best_state` included so one
          // touched concept counts — the R09 rule's own evidence). An
          // untouched band collapses to one honest line naming how much
          // lives there; nothing is deleted — `<details>` keeps every goal
          // in the DOM and one tap away, so a pack can still never hide a
          // goal (K-47) and the future band stays a promise, not a wall.
          const started = bandGoals.some((g) =>
            g.dimensions.some((d) => d.state !== "unseen" || d.best_state !== "unseen"),
          );
          if (!started) {
            const goalWord = bandGoals.length === 1 ? "goal" : "goals";
            return (
              <details
                key={band}
                className="goal-band goal-band--collapsed"
                data-band={band}
                data-band-state="collapsed"
                aria-label={`Band ${header.label}`}
              >
                <summary>
                  <span className="goal-band-title">{header.label}</span>{" "}
                  <span className="meta">
                    — {bandGoals.length} {goalWord}, not started
                  </span>
                </summary>
                <p className="meta band-gloss">{header.gloss}</p>
                <GoalBandList goals={bandGoals} allGoals={goals} />
              </details>
            );
          }
          return (
            <section
              key={band}
              className="goal-band"
              data-band={band}
              data-band-state="expanded"
              aria-label={`Band ${header.label}`}
            >
              <h2>{header.label}</h2>
              <p className="meta band-gloss">{header.gloss}</p>
              <GoalBandList goals={bandGoals} allGoals={goals} />
            </section>
          );
        })
      )}
    </section>
  );
}

/** PROGRESS-DEPTH-001: the goal rows of one band, extracted so the expanded
 * section and the collapsed `<details>` render byte-identical detail — the
 * disclosure changes how much is VISIBLE, never what exists. */
function GoalBandList({ goals, allGoals }: { goals: GoalCard[]; allGoals: GoalCard[] }) {
  return (
    <ul className="goal-list">
      {goals.map((g) => (
        <li key={g.id} data-locked={g.locked ? "yes" : "no"}>
          <strong>{g.description}</strong>
          {g.locked ? (
            <span className="badge">locked</span>
          ) : (
            <span className="badge badge--open">open</span>
          )}
          <ul className="goal-dims">
            {g.dimensions.map((d) => (
              <li key={d.modality} data-coverage={`${d.concepts_seen}/${d.concepts_total}`}>
                <span className="meta">{modalityLabel(d.modality)}</span>{" "}
                <span data-state={d.state}>{STATE_LABELS[d.state] ?? d.state}</span>
                {/* PROGRESS-STATS-001 (U14): the same derived state ladder,
                    drawn as a bar toward the modality gate. Dependency-free
                    SVG; the a11y contract matches SessionChrome's progressbar
                    semantics. */}
                <DimProgress
                  pct={d.progress_pct}
                  keyId={`goal:${g.id}:${d.modality}`}
                  ariaLabel={`${modalityLabel(d.modality)} toward “${g.description}”: ${d.progress_pct}% of the gate`}
                />
                {/* R09: the headline state is the weakest declared concept,
                    so a goal with one strong concept and several untouched
                    ones cannot read as achieved. The furthest concept is
                    named as an exemplar and the remaining coverage stated. */}
                {d.concepts_total > 1 && d.state !== d.best_state ? (
                  // UI-HYGIENE-001: the furthest concept is named by its
                  // readable word (R09 kept the coverage honest); the raw
                  // pack id stays out of the learner's view.
                  <span className="meta">
                    {" "}
                    — {d.concepts_seen} of {d.concepts_total} parts have evidence; one part is
                    already {STATE_LABELS[d.best_state] ?? d.best_state}
                  </span>
                ) : null}
              </li>
            ))}
          </ul>
          {g.locked && (
            <p className="meta">
              {(() => {
                const hard = g.prerequisites.filter((p) => p.strength === "hard");
                const missing = hard.filter((p) => !p.satisfied);
                const done = hard.length - missing.length;
                return (
                  <>
                    Grows with ({done} of {hard.length} met):{" "}
                    {missing
                      .map((pre) => {
                        // UI-HYGIENE-001: a prerequisite names a capability
                        // by its human description (goals carry every goal
                        // in this pack); never the raw goal or content id,
                        // and never a kebab dimension.
                        const named = allGoals.find((g) => g.id === pre.target);
                        const state = STATE_LABELS[pre.required_state] ?? pre.required_state;
                        return `${named ? `“${named.description}”` : "another capability"} — ${state} in ${modalityLabel(pre.dimension)}`;
                      })
                      .join("; ")}
                  </>
                );
              })()}
            </p>
          )}
          {!g.assessed && <p className="meta">No assessment defined for this goal yet.</p>}
        </li>
      ))}
    </ul>
  );
}
