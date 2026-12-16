/**
 * APP-SPLIT-003I: the scenario-surface wiring slice, moved out of App()
 * without behavior change. App.tsx still owns every hook and all scenario
 * state; this module owns the bodies of the scenario session family
 * (openScenarios, startScenario, attemptScenario, supportScenario,
 * recoveryScenario, transferScenario, transferAnswerScenario,
 * finishScenario) — K-01: the dialogue graph, intents, recovery ladder and
 * transfers all come from pack data via the native runtime; the UI only
 * sends ids and intent labels. The deps object is built once per render in
 * App() (after every referenced binding is in scope) and the thin wrappers
 * App keeps are hoisted `function` declarations called only from JSX event
 * handlers and openMode — no boot effect reads this bundle, so there is no
 * TDZ race. Same pattern as APP-SPLIT-003A..H.
 */
import type {
  ScenarioOutcomeView,
  ScenarioStepResult,
  ScenarioSummaryView,
  ScenarioView,
} from "../scenario";
import { errorMessage, type Invoke } from "./primitives";

/** Every dependency of the scenario wiring slice: plain render values +
 *  setters (no hooks). Mirrors exactly what the old inline closures in
 *  App() captured. */
export interface ScenarioWiringDeps {
  inv: Invoke | null;
  profileId: string | null;
  // Only `scenarioActive` is read by the bodies; the rest are write-only.
  scenarioActive: ScenarioView | null;
  // Narrow setter over App's route union (mirrors mine-wiring's "words").
  setRoute: (v: "scenarios") => void;
  setScenarioList: (v: ScenarioSummaryView[]) => void;
  setScenarioActive: (v: ScenarioView | null) => void;
  setScenarioStep: (v: ScenarioStepResult | null) => void;
  setScenarioOutcome: (v: ScenarioOutcomeView | null) => void;
  setScenarioError: (v: string | null) => void;
  setScenarioTransferResult: (v: string | null) => void;
}
export async function runOpenScenarios(deps: ScenarioWiringDeps): Promise<void> {
  const {
    inv,
    profileId,
    setRoute,
    setScenarioList,
    setScenarioActive,
    setScenarioStep,
    setScenarioOutcome,
    setScenarioError,
  } = deps;

  setRoute("scenarios");
  setScenarioActive(null);
  setScenarioStep(null);
  setScenarioOutcome(null);
  setScenarioError(null);
  if (inv && profileId) {
    try {
      setScenarioList((await inv("scenario_list", { profileId })) as ScenarioSummaryView[]);
    } catch (e) {
      setScenarioList([]);
      setScenarioError(errorMessage(e));
    }
  }
}

export async function runStartScenario(
  deps: ScenarioWiringDeps,
  scenarioId: string,
): Promise<void> {
  const {
    inv,
    profileId,
    setScenarioActive,
    setScenarioStep,
    setScenarioOutcome,
    setScenarioError,
  } = deps;

  if (!inv || !profileId) return;
  setScenarioError(null);
  setScenarioOutcome(null);
  setScenarioStep(null);
  try {
    setScenarioActive((await inv("scenario_start", { profileId, scenarioId })) as ScenarioView);
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}

export async function runAttemptScenario(deps: ScenarioWiringDeps, intent: string): Promise<void> {
  const { inv, profileId, scenarioActive, setScenarioActive, setScenarioStep, setScenarioError } =
    deps;

  if (!inv || !profileId || !scenarioActive) return;
  setScenarioError(null);
  try {
    const step = (await inv("scenario_attempt", {
      profileId,
      scenarioId: scenarioActive.scenario_id,
      intent,
    })) as ScenarioStepResult & { view: ScenarioView };
    setScenarioStep({ result: step.result, recovery: step.recovery, completed: step.completed });
    setScenarioActive(step.view);
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}

export async function runSupportScenario(deps: ScenarioWiringDeps, level: number): Promise<void> {
  const { inv, profileId, scenarioActive, setScenarioActive, setScenarioError } = deps;

  if (!inv || !profileId || !scenarioActive) return;
  setScenarioError(null);
  try {
    setScenarioActive(
      (await inv("scenario_support", {
        profileId,
        scenarioId: scenarioActive.scenario_id,
        level,
      })) as ScenarioView,
    );
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}

export async function runRecoveryScenario(
  deps: ScenarioWiringDeps,
  recoveryId: string,
): Promise<void> {
  const { inv, profileId, scenarioActive, setScenarioActive, setScenarioStep, setScenarioError } =
    deps;

  if (!inv || !profileId || !scenarioActive) return;
  setScenarioError(null);
  setScenarioStep(null);
  try {
    setScenarioActive(
      (await inv("scenario_recovery", {
        profileId,
        scenarioId: scenarioActive.scenario_id,
        recoveryId,
      })) as ScenarioView,
    );
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}

export async function runTransferScenario(
  deps: ScenarioWiringDeps,
  variantId: string,
): Promise<void> {
  const {
    inv,
    profileId,
    scenarioActive,
    setScenarioActive,
    setScenarioError,
    setScenarioTransferResult,
  } = deps;

  if (!inv || !profileId || !scenarioActive) return;
  setScenarioError(null);
  // SCENARIO-TRANSFER-001: this opens the variant's practice payload;
  // it never marks a transfer done.
  setScenarioTransferResult(null);
  try {
    setScenarioActive(
      (await inv("scenario_transfer", {
        profileId,
        scenarioId: scenarioActive.scenario_id,
        variantId,
      })) as ScenarioView,
    );
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}

export async function runTransferAnswerScenario(
  deps: ScenarioWiringDeps,
  answer: string,
): Promise<void> {
  const {
    inv,
    profileId,
    scenarioActive,
    setScenarioActive,
    setScenarioError,
    setScenarioTransferResult,
  } = deps;

  if (!inv || !profileId || !scenarioActive) return;
  setScenarioError(null);
  try {
    const res = (await inv("scenario_transfer_answer", {
      profileId,
      scenarioId: scenarioActive.scenario_id,
      answer,
    })) as { result: string; done: boolean; view: ScenarioView };
    setScenarioTransferResult(res.result);
    setScenarioActive(res.view);
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}

export async function runFinishScenario(deps: ScenarioWiringDeps): Promise<void> {
  const {
    inv,
    profileId,
    scenarioActive,
    setScenarioList,
    setScenarioActive,
    setScenarioStep,
    setScenarioOutcome,
    setScenarioError,
  } = deps;

  if (!inv || !profileId || !scenarioActive) return;
  setScenarioError(null);
  try {
    setScenarioOutcome(
      (await inv("scenario_finish", {
        profileId,
        scenarioId: scenarioActive.scenario_id,
      })) as ScenarioOutcomeView,
    );
    setScenarioActive(null);
    setScenarioStep(null);
    setScenarioList((await inv("scenario_list", { profileId })) as ScenarioSummaryView[]);
  } catch (e) {
    setScenarioError(errorMessage(e));
  }
}
