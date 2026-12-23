// Shared base fixture for the Onboarding screen (ARCH-HOTSPOT-2026-12-23).
//
// The three Onboarding-consuming tests (onboarding.test.tsx,
// onboard-feel.test.tsx, a11y.test.tsx) each hand-rolled the same ~22-line
// block of no-op handler defaults for a growing OnboardingProps interface —
// every new required field was a synchronized 3-file edit, the same churn
// multiplier the mine-fixture (2026-12-14) and path-node-fixture (2026-12-03)
// folds removed. The shared core now lives here verbatim; each test keeps
// ONLY the fields that genuinely differ for it (notice, packs,
// speechComponents) as explicit call-site overrides.
import type { OnboardingProps } from "./onboarding";

/**
 * `notice` and `packs` are REQUIRED overrides — they are precisely the
 * fields that genuinely differ per test, so the factory deliberately
 * carries no defaults for them and no test can pick them up by accident.
 */
export type OnboardingFixtureOverrides = {
  notice: OnboardingProps["notice"];
  packs: OnboardingProps["packs"];
} & Partial<Omit<OnboardingProps, "notice" | "packs">>;

export function onboardingPropsFixture(overrides: OnboardingFixtureOverrides): OnboardingProps {
  return {
    step: "welcome",
    selectedPack: null,
    installed: [],
    profileName: "",
    onProfileName: () => {},
    onCreateProfile: () => {},
    onSelectPack: () => {},
    onInstall: () => {},
    onUpdatePack: () => {},
    onLocatePack: () => {},
    onSkipPack: () => {},
    onEnableMic: () => {},
    onSkipMic: () => {},
    onInstallSpeech: () => {},
    onSkipSpeech: () => {},
    onStartSpeech: () => {},
    speechComponents: [],
    onContinue: () => {},
    onResume: () => {},
    onCreateNew: () => {},
    ...overrides,
  };
}
