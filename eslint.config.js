import js from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  {
    ignores: [
      "node_modules/**",
      "target/**",
      "dist/**",
      ".venv/**",
      // FIX-CI-DRIFT-GUARD-001: versioned local venv (.venv-py312) built by
      // ci.sh + the .impeccable editor-hook cache - generated, absent in CI.
      ".venv-*/**",
      "**/.impeccable/**",
      "**/dist/**",
      "apps/desktop/src-tauri/**",
      "tools/**",
      "audit/**",
      "tmp/**",
      // Local capture-harness bundles and evidence scripts are dev
      // artifacts (build outputs / recorded runs), not linted source.
      "apps/desktop/dist-mobile/**",
      "apps/desktop/dist-history/**",
      "apps/desktop/dist-empty-states/**",
      "apps/desktop/dist-accumulation/**",
      "state/evidence/**",
    ],
  },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    // Dev tooling under scripts/ runs in Node (the MOBILE-UX-001 evidence
    // capture); browser libs are not its environment.
    files: ["scripts/**/*.mjs"],
    languageOptions: {
      globals: {
        process: "readonly",
        console: "readonly",
        fetch: "readonly",
        setTimeout: "readonly",
        Buffer: "readonly",
        WebSocket: "readonly",
      },
    },
  },
  {
    rules: {
      "@typescript-eslint/no-unused-vars": [
        "error",
        { argsIgnorePattern: "^_", varsIgnorePattern: "^_" },
      ],
    },
  },
);
