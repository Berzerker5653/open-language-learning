import type { ScenarioPanelProps } from "./scenario";

/** Shared inert props for the two ScenarioPanel markup suites. */
export function scenarioPanelStubProps(
  props: Pick<ScenarioPanelProps, "scenarios" | "active">,
): ScenarioPanelProps {
  return {
    ...props,
    lastStep: null,
    outcome: null,
    error: null,
    onStart: () => {},
    onAttempt: () => {},
    onSupport: () => {},
    onRecovery: () => {},
    onTransfer: () => {},
    onTransferAnswer: () => {},
    onFinish: () => {},
    onBack: () => {},
  };
}
