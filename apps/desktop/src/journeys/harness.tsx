/**
 * JOURNEY-SUITE-001: the harness the mounted learner journeys run on.
 *
 * App.tsx reaches the engine through one seam: `detectInvoke()` probes
 * `window.__TAURI_INTERNALS__`, and when it is present every command goes
 * through `@tauri-apps/api/core`'s `invoke`, which calls that object's own
 * `invoke(cmd, args, options)`. Installing that object is the whole contract,
 * so the shipped `<App/>` mounts under React 19 against a real DOM with no
 * production-side test hook: the journeys below click the same controls a
 * learner clicks and read the same text a learner reads.
 *
 * `LearnerEngine` is a state machine over the commands App.tsx actually
 * issues (names and payload shapes taken from its call sites), not an echo
 * chamber: installing a pack moves it into `installed_packs`, a switch changes
 * what `active_pack` answers, an attempt counts as a recorded event, and a
 * restore reads back the JSON bundle the export wrote. A command nobody
 * implements fails loudly instead of answering `null`.
 */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { expect } from "vitest";
import { App } from "../App";
import type { PackCandidate, ProfileSummary } from "../onboarding";
import type {
  NextGoalView,
  PlannedItem,
  SessionPlan,
  WorldEnvironment,
  FirstRunStep,
} from "../home";
import type { MemoryStats } from "../memory-stats";
import type {
  AlignerStatus,
  CatalogEntry,
  DeviceTier,
  InstalledPack,
  PackClaims,
} from "../language";
import type { DictationResult, DictationSentence } from "../dictation";
import type { PracticeTaskView } from "../practice";
import type { LessonContent, LessonPlan } from "../lesson";
import type { DisplaySettingsView } from "../stress";
import type { BuildIdentity, ImportOutcome, ImportPreview } from "../settings";
import type { KanaKeyboardMode, RomajiMode } from "../settings";

/** React 19 refuses `act` unless the host says the environment supports it. */
(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

/** The engine's fixed "this profile has no language chosen" token (App.tsx
 * PACK_ABSENCE_TOKENS); the app translates it into the sentence it shows. */
const NO_PACK_TOKEN = "no active language pack";

/** lib.rs CAPSTONE_ITEM_CAP / CAPSTONE_ITEM_SECONDS mirrored: the section
 * review runs at most 16 items, 30 seconds each. The fixture keeps the
 * engine's own numbers rather than inventing its own. */
const CAPSTONE_ITEM_CAP = 16;
const CAPSTONE_ITEM_SECONDS = 30;

export const JA = "org.openlanguage.ja-jp.reference";
const EO = "org.openlanguage.eo-demo";
/** RU-MODALITY-PRACTICE-001: the RU pack the modality journeys run on.
 * The catalog entry mirrors the shipped pack verbatim: id, display name,
 * version, and maturity are `languages/ru-RU/manifest.yaml`'s own values
 * (`org.openlanguage.ru-ru.reference`, "Russian Reference Pack", 0.4.2,
 * experimental), and the content ids are the real ones from
 * languages/ru-RU/curriculum/units/818-b2j-style-revision.yaml (unit
 * `ru.unit.b2.jstyle-03`, goal `ru.goal.b2.style-register`, sentences
 * `ru.sent.b2.j1`..`j4`). For UPPERBAND-TASK-JOURNEYS-001 the fixture
 * also mirrors the a2 past-events sentences, lexicon rows, grammar
 * concepts and unit lessons from curriculum/units/810-a2j-past-day.yaml,
 * 811-a2j-past-workday.yaml, sentences/journeys-2026-10-14.jsonl,
 * lexicon/pastevents.jsonl and grammar/concepts.jsonl. */
export const RU = "org.openlanguage.ru-ru.reference";

/** The RU sentences the fixture declares: shared by the pack's sentence
 * list, the lesson fixture, and the `practice_task` answer spaces — one
 * source for the declared data, as one file is for a real pack. */
const RU_SENTENCES: DictationSentence[] = [
  {
    id: "ru.sent.b2.j1",
    text: "Посмотрите, пожалуйста, третий абзац и исправьте ошибку.",
    reading: "Посмотрите, пожалуйста, третий абзац и исправьте ошибку.",
    gloss: "Please look at the third paragraph and correct the mistake.",
  },
  {
    id: "ru.sent.b2.j2",
    text: "Подпишите, пожалуйста, последнюю страницу и сверьте надписи.",
    reading: "Подпишите, пожалуйста, последнюю страницу и сверьте надписи.",
    gloss: "Please sign the last page and check the annotations.",
  },
  {
    id: "ru.sent.b2.j3",
    text: "Перед отправкой письма сверьте цифры: опечатка меняет смысл.",
    reading: "Перед отправкой письма сверьте цифры: опечатка меняет смысл.",
    gloss: "Before sending the letter, check the figures: a typo changes the meaning.",
  },
  {
    id: "ru.sent.b2.j4",
    text: "Прежде чем отвечать на письмо, уточните форму обращения.",
    reading: "Прежде чем отвечать на письмо, уточните форму обращения.",
    gloss: "Before replying to the letter, check the form of address.",
  },
  {
    id: "ru.sent.a2.j1",
    text: "Вчера вечером мы были в театре, а потом ужинали дома.",
    reading: "Вчера вечером мы были в театре, а потом ужинали дома.",
    gloss: "Yesterday evening we were at the theatre, and then we had dinner at home.",
  },
  {
    id: "ru.sent.a2.j2",
    text: "В прошлом году я ездил в Москву и много гулял.",
    reading: "В прошлом году я ездил в Москву и много гулял.",
    gloss: "Last year I went to Moscow (and came back) and walked a lot.",
  },
  {
    id: "ru.sent.a2.j3",
    text: "Утром она была на работе, а вечером писала письма.",
    reading: "Утром она была на работе, а вечером писала письма.",
    gloss: "In the morning she was at work, and in the evening she wrote letters.",
  },
];

/** The resolved content `lesson_plan_at` hands back for the ids one
 * activity declares (lib.rs: every content ref becomes a LessonContent). */
const ruLessonContent = (...ids: string[]): LessonContent[] =>
  ids.map((id) => {
    const s = RU_SENTENCES.find((x) => x.id === id)!;
    return {
      content_id: s.id,
      kind: "sentence",
      display: s.text,
      reading: s.reading,
      gloss: s.gloss,
    };
  });

/** The two lexicon rows unit 818 declares, verbatim from
 * `languages/ru-RU/lexicon/style4.jsonl` (`ru.lex.style.nadpiska`,
 * `ru.lex.style.sveryat`). */
const RU_LEXICON = [
  {
    id: "ru.lex.style.nadpiska",
    surface: "надписка",
    reading: "надпи́ска",
    gloss: "inscription, overwriting",
  },
  {
    id: "ru.lex.style.sveryat",
    surface: "сверять",
    reading: "сверя́ть",
    gloss: "to check against, collate",
  },
];

/** The three past-events lexicon rows the upper-band fixture mirrors,
 * verbatim from `languages/ru-RU/lexicon/pastevents.jsonl`
 * (`ru.lex.pastevents.vchera`, `ru.lex.pastevents.byli`,
 * `ru.lex.pastevents.gulyat`). A sibling of `RU_LEXICON`, never merged
 * into it: `RU_LEXICON`'s glosses are unit 818's choice pool, and this
 * family pools only its own three glosses, each row answering itself. */
const RU_PASTEVENTS_LEXICON = [
  {
    id: "ru.lex.pastevents.vchera",
    surface: "вчера",
    reading: "вчера́",
    gloss: "yesterday",
  },
  {
    id: "ru.lex.pastevents.byli",
    surface: "были",
    reading: "бы́ли",
    gloss: "were",
  },
  {
    id: "ru.lex.pastevents.gulyat",
    surface: "гулять",
    reading: "гуля́ть",
    gloss: "to walk",
  },
  {
    id: "ru.lex.pastevents.byla",
    surface: "была",
    reading: "была́",
    gloss: "was (f)",
  },
  {
    id: "ru.lex.pastevents.rabotal",
    surface: "работать",
    reading: "рабо́тать",
    gloss: "to work",
  },
];

/** The RU lexicon family the placement journey runs against, verbatim from
 * `languages/ru-RU/lexicon/greetings.jsonl` (first four rows). A third
 * sibling family: its glosses pool only among themselves. */
const RU_GREETINGS_LEXICON = [
  {
    id: "ru.lex.greetings.zdravstvuyte",
    surface: "здравствуйте",
    reading: "здра́вствуйте",
    gloss: "hello (polite greeting)",
  },
  {
    id: "ru.lex.greetings.dobroe-utro",
    surface: "доброе утро",
    reading: "до́брое у́тро",
    gloss: "good morning",
  },
  {
    id: "ru.lex.greetings.dobryy-den",
    surface: "добрый день",
    reading: "до́брый день",
    gloss: "good afternoon; good day",
  },
  {
    id: "ru.lex.greetings.dobryy-vecher",
    surface: "добрый вечер",
    reading: "до́брый ве́чер",
    gloss: "good evening",
  },
];

/** Placement for the RU pack, mirrored from the engine's measured answers on
 * the pinned reference pack — lib.rs
 * `the_russian_reference_packs_first_placement_question_builds` pins the
 * eight-pair plan and the abstention reasons there. This fixture mirrors
 * only the pairs it carries content for: the FIRST planned pair, plus the
 * two abstentions that test renders must show, with the engine's own
 * machine-readable reason strings. */
const RU_PLACEMENT_PLAN = [
  {
    assessment_id: "ru.assess.on-ramp.greetings-recognition",
    goal_id: "ru.goal.on-ramp.greetings",
    content_id: "ru.lex.greetings.zdravstvuyte",
    modality: "recall-meaning",
  },
];
const RU_PLACEMENT_COVERAGE = [
  {
    assessment_id: "ru.assess.on-ramp.greetings-recognition",
    goal_id: "ru.goal.on-ramp.greetings",
    status: "planned",
  },
  {
    assessment_id: "ru.assess.on-ramp.cyrillic-recognition",
    goal_id: "ru.goal.on-ramp.cyrillic",
    status: "modality-unsupported",
    reason: "builder-refused:recall-meaning:ru.orth.cyrillic.a:unknown practice target",
  },
  {
    assessment_id: "ru.assess.on-ramp.greetings-writing",
    goal_id: "ru.goal.on-ramp.greetings",
    status: "no-runner",
    reason: "no-auto-runner-for-assessment-modality:writing",
  },
];
/** The grammar concepts the fixtures mirror, verbatim (name and
 * definition) from `languages/ru-RU/grammar/concepts.jsonl`: unit 818's
 * two, then the past-events unit's three (rows 26, 27 and 166). */
const RU_GRAMMAR = [
  {
    id: "ru.grammar.b2.imperative-vy-forms",
    name: "Вы-form commands: -ите imperatives",
    definition:
      "Polite requests to one person addressed as Вы use the -ите imperative: посмотрите, подпишите, сверьте, уточните, and with a prefix such as по-: посмотрите. The same verb in the informal ты form ends in -и/-ь (посмотри), which is appropriate only where ты address fits; mixing the forms is a register error, not a grammar error. Add пожалуйста for courtesy; перед отправкой/сверьте belong to written workflow phrasing.",
  },
  {
    id: "ru.grammar.b2.prefixed-noun-forms",
    name: "Prefixed result nouns: запись, надписка, переписка",
    definition:
      "Russian forms result/action nouns from prefixed verbs with the -к suffix: записать → запись (an entry, a record), надписать → надписка (an overwriting, an inscription), переписать → переписка (correspondence). The prefix changes meaning in ways a learner cannot always predict, so each noun needs its own dictionary check; glosses here are working labels.",
  },
  {
    id: "ru.grammar.a2.past-tense",
    name: "Past tense",
    definition:
      "Past tense uses the -л ending agreeing in gender: я читал, она читала, оно было, они были. Learn the supplied past forms as given; do not invent new stems.",
  },
  {
    id: "ru.grammar.a2.time-connectors",
    name: "Time sequence connectors",
    definition:
      "Sequence events with сначала (first), потом (then) and потом again; place vchera or segodnya at the start: Сначала работа, потом встреча. Do not decline these connectors.",
  },
  {
    id: "ru.grammar.a2.past-motion-hodil",
    name: "ходил / ездил for past 'went (and came back)'",
    definition:
      "For a completed visit one usually uses был/была + place, or the past of the indeterminate motion verbs ходить/ездить: вчера я ходил в театр, в прошлом году я ездил в Москву. These forms imply the round trip is over; the direction-specific пошёл/поехал describe the departure and need their own lesson. Learn the supplied forms as given.",
  },
];

/** How lib.rs's grammar resolve shapes a grammar content ref: the concept's
 * name as display, its definition as explanation, no reading and no gloss. */
const ruGrammarContent = (...ids: string[]): LessonContent[] =>
  RU_GRAMMAR.filter((g) => ids.includes(g.id)).map((g) => ({
    content_id: g.id,
    kind: "grammar",
    display: g.name,
    explanation: g.definition,
  }));

/** How it shapes a lexicon ref: surface, reading, and gloss together. */
const ruLexiconContent = (...ids: string[]): LessonContent[] =>
  [...RU_LEXICON, ...RU_PASTEVENTS_LEXICON]
    .filter((w) => ids.includes(w.id))
    .map((w) => ({
      content_id: w.id,
      kind: "lexicon",
      display: w.surface,
      reading: w.reading,
      gloss: w.gloss,
    }));

/** The bytes the RU media answers stand in for. The shipped pack declares
 * these four assets in `languages/ru-RU/media/manifest.jsonl` (one of 4856
 * rows, every one of them `provenance: model-output`, synthesizer
 * `qwen3-tts`), but the generated `.wav` files are gitignored — the fixture
 * answers the row's shape (24 kHz mono PCM WAV base64), not 5.9 seconds of
 * qwen3-tts output. */
const RU_MEDIA_WAV_B64 = (() => {
  const sampleRate = 24000;
  const samples = 2400;
  const bytes = 44 + samples * 2;
  const buf = new ArrayBuffer(bytes);
  const view = new DataView(buf);
  const tag = (at: number, text: string) => {
    for (let i = 0; i < 4; i++) view.setUint8(at + i, text.charCodeAt(i));
  };
  tag(0, "RIFF");
  view.setUint32(4, bytes - 8, true);
  tag(8, "WAVE");
  tag(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  tag(36, "data");
  view.setUint32(40, samples * 2, true);
  for (let i = 0; i < samples; i++) {
    view.setInt16(44 + i * 2, Math.round(Math.sin(i / 10) * 8000), true);
  }
  const bytes8 = new Uint8Array(buf);
  return btoa(String.fromCharCode(...Array.from(bytes8)));
})();

// Commands that would move scheduler, mastery, plan, mined, or error-ledger
// state. Free-practice flows may not invoke ANY of them.
export const WRITE_COMMANDS = [
  "practice_submit",
  "writing_submit",
  "encounter_complete",
  "placement_submit",
  "capstone_complete",
  "mine_add",
  "mine_grade",
  "mine_new",
  "mine_remove",
  "error_review_accept",
  "error_review_grade",
  "scenario_attempt",
  "scenario_finish",
  "scenario_transfer_answer",
];

type Call = { cmd: string; args: Record<string, unknown> };

interface Word {
  id: string;
  surface: string;
  reading: string;
  gloss: string;
  choices: string[];
  answer: number;
}

interface Scheduled {
  content_id: string;
  modality: string;
  reason: PlannedItem["reason"];
  kind: PlannedItem["kind"];
  est_seconds: number;
  goal: string;
}

interface Pack {
  id: string;
  version: string;
  display_name: string;
  locale: string;
  maturity: string;
  trust_state: string;
  rtl: boolean;
  /** The manifest `scripts:` ids this pack declares — the same shape the real
   * manifests carry, and what the in-app keyboard card gates on
   * (SETTINGS-PACK-CAPABILITY-001). */
  scripts: string[];
  /** The manifest `settings_capabilities:` ids this pack grants (e.g.
   * `romanization-display`) — SETTINGS-SCOPE-001. Mirrors the shipped
   * manifests: the JA fixtures grant the romanization settings section, the
   * RU/EO fixtures declare none. */
  settings_capabilities: string[];
  /** Whether the pack carries character data — the engine's `kanji_available`
   * answer, and the only thing that decides if the hub shows the Kanji card. */
  kanji: boolean;
  /** The cards `kanji_list` hands the drill: empty when the pack teaches no
   * characters — the same fact `kanji_available` reports. */
  drills: {
    id: string;
    character: string;
    radicals: string[];
    /** The choice pool lib.rs `kanji_task_build` draws on: meanings for a
     * meaning drill, readings for a reading drill. */
    meanings: string[];
    readings: string[];
    mnemonic: string | null;
    status: string;
  }[];
  words: Word[];
  schedule: Scheduled[];
  sentences: DictationSentence[];
  writing: { item_id: string; prompt_text: string; answer_reading: string; answer_romaji: string };
  contrast: {
    short_unit: string;
    long_unit: string;
    short_text: string;
    long_text: string;
    contrast_id: string;
    feature_id: string;
    description: string;
    measure: string | null;
  } | null;
  /** The authored unit lessons this pack hands `lesson_plan`, in pack
   * order: `lesson_plan` answers a content id with the FIRST lesson whose
   * stage content declares it — mirroring `lesson_plan_at` in lib.rs,
   * which resolves a content id to the first unit declaring it — and only
   * when none of them does does the word-shaped fallback answer run.
   * Empty when the pack's fixture carries no authored unit. */
  lessons: LessonPlan[];
  /** Pack-declared cloze targets per sentence id, mirrored from the real
   * pack's `cloze_targets`; the first is the target the typed cloze blanks. */
  clozeTargets: Record<string, string[]>;
}

/** WRITE-PRACTICE-001 fixtures: what the fake `writing_check` knows, per
 * pack — mirrors the reference packs' lexicon for a tiny hand-picked set,
 * including the ja kanji VARIANT (美味しい for おいしい) so the usage-chip
 * leg proves the accepted-form matcher end to end. */
const RU_FIXTURE_WRITING = {
  targets: [
    { item_id: "ru.lex.routines.kofe", surface: "кофе", gloss: "coffee" },
    { item_id: "ru.lex.routines.utro", surface: "утро", gloss: "morning" },
  ],
  cues: ["Write about your morning today.", "Describe your favourite food."],
  known: new Set(["кофе", "утро"]),
  forms: {
    "ru.lex.routines.kofe": ["кофе"],
    "ru.lex.routines.utro": ["утро"],
  } as Record<string, string[]>,
  scriptOk: (t: string) => /^[\u0400-\u04FF]+$/.test(t),
};

const JA_FIXTURE_WRITING = {
  targets: [{ item_id: "ja.lex.adjectives.oishii", surface: "おいしい", gloss: "delicious" }],
  cues: ["Write about food you like.", "Describe your day."],
  known: new Set(["おいしい", "美味しい"]),
  forms: {
    "ja.lex.adjectives.oishii": ["おいしい", "美味しい"],
  } as Record<string, string[]>,
  scriptOk: (t: string) => !/[A-Za-z]/.test(t),
};

const PACKS: Record<string, Pack> = {
  [JA]: {
    id: JA,
    version: "0.4.0",
    display_name: "Japanese — reference lexicon (EDRDG-derived)",
    locale: "ja-JP",
    maturity: "community",
    trust_state: "community",
    rtl: false,
    scripts: ["ja.orth.hiragana", "ja.orth.katakana", "ja.orth.kanji", "ja.orth.latin"],
    settings_capabilities: ["romanization-display"],
    kanji: true,
    drills: [
      // The three shapes the shipped ja-JP pack actually contains: a list of
      // parts (祖母), a character listed as its own only element (一), and a
      // list of writing strokes (八 -> ハ). See docs/03 on the drill's rule.
      {
        id: "ja.kan.demo.obaasan",
        character: "祖母",
        radicals: ["女", "亻", "木"],
        meanings: ["grandmother"],
        readings: ["そぼ"],
        mnemonic: null,
        status: "new",
      },
      {
        id: "ja.kan.demo.ichi",
        character: "一",
        radicals: ["一"],
        meanings: ["one"],
        readings: ["いち"],
        mnemonic: null,
        status: "new",
      },
      {
        id: "ja.kan.demo.hachi",
        character: "八",
        radicals: ["ハ"],
        meanings: ["eight"],
        readings: ["はち"],
        mnemonic: null,
        status: "new",
      },
    ],
    words: [
      {
        id: "ja.lex.demo.hajimemashite",
        surface: "はじめまして",
        reading: "はじめまして",
        gloss: "how do you do (first meeting)",
        choices: ["how do you do (first meeting)", "aunt", "goodbye", "grandmother"],
        answer: 0,
      },
      {
        id: "ja.lex.demo.obaasan",
        surface: "おばあさん",
        reading: "おばあさん",
        gloss: "grandmother",
        choices: ["grandmother", "aunt", "hello", "I (neutral polite first person)"],
        answer: 0,
      },
    ],
    schedule: [
      {
        content_id: "ja.lex.demo.hajimemashite",
        modality: "recall-meaning",
        reason: "progression",
        kind: "introduction",
        est_seconds: 90,
        goal: "greetings",
      },
      {
        content_id: "ja.lex.demo.obaasan",
        modality: "recall-meaning",
        reason: "due-review",
        kind: "review",
        est_seconds: 60,
        goal: "family",
      },
    ],
    sentences: [
      {
        id: "ja.sent.demo.obaasan",
        text: "おばあさん",
        reading: "おばあさん",
        gloss: "grandmother",
      },
      {
        id: "ja.sent.demo.hajimemashite",
        text: "はじめまして",
        reading: "はじめまして",
        gloss: "how do you do (first meeting)",
      },
    ],
    writing: {
      item_id: "ja.lex.demo.obaasan",
      prompt_text: "Write the word for: grandmother",
      answer_reading: "おばあさん",
      answer_romaji: "obaasan",
    },
    contrast: {
      short_unit: "ja.lex.demo.obasan",
      long_unit: "ja.lex.demo.obaasan",
      short_text: "おばさん",
      long_text: "おばあさん",
      contrast_id: "ja.phon.vowel-length",
      feature_id: "ja.phon.vowel-length.ratio",
      description: "Contrastive long vowel: おばさん (aunt) vs おばあさん (grandmother)",
      measure: "voiced-duration-ratio",
    },
    lessons: [],
    clozeTargets: {},
  },
  [EO]: {
    id: EO,
    version: "0.3.0",
    display_name: "Esperanto — demo lexicon",
    locale: "eo",
    maturity: "community",
    trust_state: "community",
    rtl: false,
    scripts: ["eo.orth.latin"],
    settings_capabilities: [],
    kanji: false,
    drills: [],
    words: [
      {
        id: "eo.lex.demo.saluton",
        surface: "saluton",
        reading: "saluton",
        gloss: "hello",
        choices: ["hello", "thank you", "goodbye", "water"],
        answer: 0,
      },
    ],
    schedule: [
      {
        content_id: "eo.lex.demo.saluton",
        modality: "recall-meaning",
        reason: "progression",
        kind: "introduction",
        est_seconds: 30,
        goal: "greetings",
      },
    ],
    sentences: [
      { id: "eo.sent.demo.saluton", text: "Saluton!", reading: "saluton", gloss: "hello" },
      { id: "eo.sent.demo.dankon", text: "Dankon!", reading: "dankon", gloss: "thank you" },
    ],
    writing: {
      item_id: "eo.lex.demo.saluton",
      prompt_text: "Write the greeting: hello",
      answer_reading: "saluton",
      answer_romaji: "saluton",
    },
    contrast: null,
    lessons: [],
    clozeTargets: {},
  },
  [RU]: {
    id: RU,
    version: "0.4.2",
    display_name: "Russian Reference Pack",
    locale: "ru-RU",
    maturity: "experimental",
    trust_state: "community",
    rtl: false,
    scripts: ["ru.orth.cyrillic"],
    // SETTINGS-SCOPE-001: the ru-RU reference manifest declares no settings
    // grant — with only this pack on device, Settings shows no romaji card.
    settings_capabilities: [],
    kanji: false,
    drills: [],
    words: [
      ...RU_LEXICON.map((entry) => ({
        ...entry,
        // The choice pool lib.rs draws on is the pack's own glosses, never
        // invented filler; the two unit-818 rows answer for each other.
        choices: RU_LEXICON.map((x) => x.gloss),
        answer: RU_LEXICON.indexOf(entry),
      })),
      ...RU_PASTEVENTS_LEXICON.map((entry) => ({
        ...entry,
        // The past-events family pools only its own three glosses; each
        // row answers for itself.
        choices: RU_PASTEVENTS_LEXICON.map((x) => x.gloss),
        answer: RU_PASTEVENTS_LEXICON.indexOf(entry),
      })),
      ...RU_GREETINGS_LEXICON.map((entry) => ({
        ...entry,
        // Placement questions pool over the greetings family's own glosses.
        choices: RU_GREETINGS_LEXICON.map((x) => x.gloss),
        answer: RU_GREETINGS_LEXICON.indexOf(entry),
      })),
    ],
    schedule: [
      {
        content_id: "ru.sent.b2.j2",
        modality: "comprehension-listening",
        reason: "progression",
        kind: "introduction",
        est_seconds: 60,
        goal: "style-register",
      },
      {
        content_id: "ru.sent.b2.j2",
        modality: "production-writing",
        reason: "progression",
        kind: "introduction",
        est_seconds: 90,
        goal: "style-register",
      },
      {
        content_id: "ru.sent.b2.j3",
        modality: "production-speaking",
        reason: "progression",
        kind: "introduction",
        est_seconds: 45,
        goal: "style-register",
      },
      // The review rows carry dimensions the scheduler can actually hold
      // RU evidence for: production-writing (the pack scores 1,601 writing
      // stages) and recall-meaning (the 20 recall/reading stages RU
      // declares). Both have a runner, so both are startable. RU has no
      // comprehension-reading evidence at all, so that dimension — and the
      // inert "no practice runner" row it would produce — is a ja-JP fact
      // (1,560 unrunnable declared activities), not a Russian prop.
      {
        content_id: "ru.lex.style.nadpiska",
        modality: "production-writing",
        reason: "due-review",
        kind: "review",
        est_seconds: 40,
        goal: "style-register",
      },
      {
        content_id: "ru.lex.style.sveryat",
        modality: "recall-meaning",
        reason: "due-review",
        kind: "review",
        est_seconds: 30,
        goal: "style-register",
      },
    ],
    sentences: RU_SENTENCES,
    writing: {
      item_id: "ru.lex.style.nadpiska",
      prompt_text: "Write the word for: inscription, overwriting",
      answer_reading: "надписка",
      answer_romaji: "nadpiska",
    },
    contrast: null,
    // The stage sets the engine answers for this pack's authored units.
    // First unit 818's REAL five
    // (languages/ru-RU/curriculum/units/818-b2j-style-revision.yaml, ids,
    // types, modalities, and support levels verbatim), each labelled by the
    // engine's own `stage_kind` and named by its `activity_runner` table
    // (lib.rs). Every pair this unit declares has a runner — encounter-read
    // is the presentation pair the shipped RU pack declares 1609 times, and
    // the engine runs it — so, unlike the earlier fixture, there is no
    // declared-but-unrunnable stage here to fake. Then the A2 past-events
    // pair the UPPERBAND-TASK-JOURNEYS-001 journey runs: units
    // 810-a2j-past-day.yaml and 811-a2j-past-workday.yaml, every stage's
    // id, type, modality and support level verbatim from the YAML, the
    // `stage_kind` and `runner` the engine's tables (lib.rs) compute for
    // those pairs, and the content refs each activity declares resolved by
    // the fixture's own resolvers — including unit 811's two extra lexicon
    // refs (`ru.lex.pastevents.byla`, `ru.lex.pastevents.rabotal`), mirrored
    // verbatim from `languages/ru-RU/lexicon/pastevents.jsonl`, so the
    // changed-context unit resolves every ref it declares. The delayed-reuse
    // unit 812 is phase-gated
    // (`requires_unit: jpast-01 at supported`) and is NOT mirrored: no
    // frontend request may be planned from it at this surface.
    lessons: [
      {
        unit_id: "ru.unit.b2.jstyle-03",
        goal_id: "ru.goal.b2.style-register",
        title: "Повтор: правка и отправка",
        summary:
          "посмотрите, сверьте, уточните — отсроченное повторное использование регистровой правки.",
        stages: [
          {
            activity_id: "ru.activity.b2.u818-grammar",
            activity_type: "encounter-read",
            stage_kind: "encounter",
            runner: "encounter",
            modality: "reading",
            support_level: 1,
            content: ruGrammarContent(
              "ru.grammar.b2.imperative-vy-forms",
              "ru.grammar.b2.prefixed-noun-forms",
            ),
          },
          {
            activity_id: "ru.activity.b2.u818-cloze",
            activity_type: "cloze",
            stage_kind: "scaffolded",
            runner: "cloze",
            modality: "writing",
            support_level: 1,
            content: ruLessonContent("ru.sent.b2.j2", "ru.sent.b2.j4"),
          },
          {
            activity_id: "ru.activity.b2.u818-write",
            activity_type: "recall",
            stage_kind: "independent",
            runner: "typed",
            modality: "writing",
            support_level: 0,
            content: [
              ...ruLessonContent(
                "ru.sent.b2.j1",
                "ru.sent.b2.j2",
                "ru.sent.b2.j3",
                "ru.sent.b2.j4",
              ),
              ...ruLexiconContent("ru.lex.style.nadpiska", "ru.lex.style.sveryat"),
            ],
          },
          {
            activity_id: "ru.activity.b2.u818-listen",
            activity_type: "listen-and-choose",
            stage_kind: "scaffolded",
            runner: "comprehension-listening",
            modality: "listening",
            support_level: 1,
            content: ruLessonContent(
              "ru.sent.b2.j2",
              "ru.sent.b2.j4",
              "ru.sent.b2.j1",
              "ru.sent.b2.j3",
            ),
          },
          {
            activity_id: "ru.activity.b2.u818-speak",
            activity_type: "retrieval",
            stage_kind: "independent",
            runner: "guided-speaking",
            modality: "speaking",
            support_level: 0,
            content: ruLessonContent(
              "ru.sent.b2.j2",
              "ru.sent.b2.j4",
              "ru.sent.b2.j1",
              "ru.sent.b2.j3",
            ),
          },
        ],
      },
      // Unit 810 — the sequence's input, scaffolded response and
      // independent response, in the pack's declared order (read, grammar,
      // cloze, write, listen, speak).
      {
        unit_id: "ru.unit.a2.jpast-01",
        goal_id: "ru.goal.a2.past-events",
        title: "Вчера и в прошлом году",
        summary: "были, ужинали, ездил, гулял и ходил — рассказ о завершённом вчерашнем дне.",
        stages: [
          {
            activity_id: "ru.activity.a2.u810-read",
            activity_type: "encounter-read",
            stage_kind: "encounter",
            runner: "encounter",
            modality: "reading",
            support_level: 1,
            content: [
              ...ruLessonContent("ru.sent.a2.j1", "ru.sent.a2.j2"),
              ...ruLexiconContent(
                "ru.lex.pastevents.vchera",
                "ru.lex.pastevents.byli",
                "ru.lex.pastevents.gulyat",
              ),
            ],
          },
          {
            activity_id: "ru.activity.a2.u810-grammar",
            activity_type: "encounter-read",
            stage_kind: "encounter",
            runner: "encounter",
            modality: "reading",
            support_level: 1,
            content: ruGrammarContent(
              "ru.grammar.a2.past-tense",
              "ru.grammar.a2.past-motion-hodil",
              "ru.grammar.a2.time-connectors",
            ),
          },
          {
            activity_id: "ru.activity.a2.u810-cloze",
            activity_type: "cloze",
            stage_kind: "scaffolded",
            runner: "cloze",
            modality: "writing",
            support_level: 1,
            content: ruLessonContent("ru.sent.a2.j1", "ru.sent.a2.j2"),
          },
          {
            activity_id: "ru.activity.a2.u810-write",
            activity_type: "recall",
            stage_kind: "independent",
            runner: "typed",
            modality: "writing",
            support_level: 0,
            content: [
              ...ruLessonContent("ru.sent.a2.j1", "ru.sent.a2.j2"),
              ...ruLexiconContent(
                "ru.lex.pastevents.vchera",
                "ru.lex.pastevents.byli",
                "ru.lex.pastevents.gulyat",
              ),
            ],
          },
          {
            activity_id: "ru.activity.a2.u810-listen",
            activity_type: "listen-and-choose",
            stage_kind: "scaffolded",
            runner: "comprehension-listening",
            modality: "listening",
            support_level: 1,
            content: ruLessonContent("ru.sent.a2.j1", "ru.sent.a2.j2"),
          },
          {
            activity_id: "ru.activity.a2.u810-speak",
            activity_type: "retrieval",
            stage_kind: "independent",
            runner: "guided-speaking",
            modality: "speaking",
            support_level: 0,
            content: ruLessonContent("ru.sent.a2.j1", "ru.sent.a2.j2"),
          },
        ],
      },
      // Unit 811 — the changed context, same declared shape with its own
      // ids and refs.
      {
        unit_id: "ru.unit.a2.jpast-02",
        goal_id: "ru.goal.a2.past-events",
        title: "Вчерашний рабочий день",
        summary: "была на работе, писала письма — тот же вчерашний рассказ в рабочем окружении.",
        stages: [
          {
            activity_id: "ru.activity.a2.u811-read",
            activity_type: "encounter-read",
            stage_kind: "encounter",
            runner: "encounter",
            modality: "reading",
            support_level: 1,
            content: [
              ...ruLessonContent("ru.sent.a2.j3", "ru.sent.a2.j1"),
              ...ruLexiconContent("ru.lex.pastevents.byla", "ru.lex.pastevents.rabotal"),
            ],
          },
          {
            activity_id: "ru.activity.a2.u811-grammar",
            activity_type: "encounter-read",
            stage_kind: "encounter",
            runner: "encounter",
            modality: "reading",
            support_level: 1,
            content: ruGrammarContent(
              "ru.grammar.a2.past-tense",
              "ru.grammar.a2.past-motion-hodil",
            ),
          },
          {
            activity_id: "ru.activity.a2.u811-cloze",
            activity_type: "cloze",
            stage_kind: "scaffolded",
            runner: "cloze",
            modality: "writing",
            support_level: 1,
            content: ruLessonContent("ru.sent.a2.j3"),
          },
          {
            activity_id: "ru.activity.a2.u811-write",
            activity_type: "recall",
            stage_kind: "independent",
            runner: "typed",
            modality: "writing",
            support_level: 0,
            content: [
              ...ruLessonContent("ru.sent.a2.j3"),
              ...ruLexiconContent("ru.lex.pastevents.byla", "ru.lex.pastevents.rabotal"),
            ],
          },
          {
            activity_id: "ru.activity.a2.u811-listen",
            activity_type: "listen-and-choose",
            stage_kind: "scaffolded",
            runner: "comprehension-listening",
            modality: "listening",
            support_level: 1,
            content: ruLessonContent("ru.sent.a2.j3", "ru.sent.a2.j1"),
          },
          {
            activity_id: "ru.activity.a2.u811-speak",
            activity_type: "retrieval",
            stage_kind: "independent",
            runner: "guided-speaking",
            modality: "speaking",
            support_level: 0,
            content: ruLessonContent("ru.sent.a2.j3", "ru.sent.a2.j1"),
          },
        ],
      },
    ],
    // The real `cloze_targets` of the real `ru.sent` rows this fixture
    // mirrors; the typed cloze blanks the first, as the pack declares it.
    clozeTargets: {
      "ru.sent.b2.j2": ["Подпишите", "сверьте"],
      "ru.sent.a2.j1": ["были", "ужинали"],
      "ru.sent.a2.j3": ["работе", "писала"],
    },
  },
};

/** CONTENT-CONFIRM-001: a graded-reading story for the JA fixture pack,
 * composed exactly the way lib.rs `story_view_at` composes one — sentence
 * views with their looked-up lexicon rows. Journey ids, never real pack
 * ids. */
const JA_STORY = {
  id: "ja.story.journeys.confirmation",
  title: "A quiet morning",
  description: null as string | null,
  status: "community",
  sentences: [
    {
      content_id: "ja.sent.journeys.confirm.1",
      text: "きょうしつ に ほん が おいてある",
      furigana: null as string | null,
      romaji: null as string | null,
      faded_by_mastery: false,
      gloss: "A book has been left in the classroom.",
      status: "community",
      known: [
        {
          id: "ja.lex.journeys.classroom",
          surface: "きょうしつ",
          reading: null as string | null,
          romaji: "kyoushitsu",
          gloss: "classroom",
          status: "community",
        },
      ],
      labels: [],
    },
    {
      content_id: "ja.sent.journeys.confirm.2",
      text: "あした また きます",
      furigana: null as string | null,
      romaji: null as string | null,
      faded_by_mastery: false,
      gloss: "I will come again tomorrow.",
      status: "community",
      known: [],
      labels: [],
    },
  ],
};

/** READER-FLOW-001 norm-token (wire contract, mirrored exactly): remove
 * U+0301, lowercase, strip leading/trailing non-letters, NFC. */
function normWireToken(token: string): string {
  return token
    .replace(/\u0301/g, "")
    .toLowerCase()
    .replace(/^[^\p{L}]+/u, "")
    .replace(/[^\p{L}]+$/u, "")
    .normalize("NFC");
}

interface Profile {
  id: string;
  display_name: string;
  active: string | null;
  /** Pack installs attributed to this profile (the bundle's `pack_installations`). */
  installs: string[];
  schedule: Scheduled[];
  budget: number;
  micEnabled: boolean;
  romaji: RomajiMode;
  kana: KanaKeyboardMode;
  events: number;
  goals: number;
  savedWords: number;
  /** CAPSTONE-WIRING-TEST-001: the goals whose units the learner has
   * completed — what `unit_path` reports done and what unlocks the band
   * section's capstone node. Only seeded via the scenario's `capstone`
   * option; every other fixture profile stays exactly as before. */
  unitsDone: Set<string>;
  /** Whether this profile's world carries capstone nodes at all — the
   * scenario opt-in that gates emission, so existing journeys' node
   * counts never shift. */
  capstoneWorld: boolean;
  /** Recorded capstone attempts by section key (band_key mirror): what
   * `capstone_complete` writes and `unit_path` reads back. */
  capstoneAttempts: Map<string, { passed: boolean }>;
  /** Graded practice submits keyed by the engine's attempt-group shape
   * `<sessionId>:<contentId>` — the evidence rows `capstone_complete`
   * recounts. The UI's tallies are never trusted, mirroring lib.rs. */
  gradedGroups: Set<string>;
  /** Content ids with at least one Correct graded practice event — the
   * fixture's honest stand-in for the mastery-derived refs_done. */
  correctContent: Set<string>;
}

/** What the caller asks the fake world to look like before the app mounts. */
type Scenario = {
  profiles?: {
    id: string;
    display_name: string;
    active?: string | null;
    micEnabled?: boolean;
    kana?: KanaKeyboardMode;
    events?: number;
    savedWords?: number;
    goals?: number;
    /** The rows this profile's plan is built from, used in place of the
     * pack's fixture schedule (the constructor falls back to it). */
    schedule?: Scheduled[];
    /** CAPSTONE-WIRING-TEST-001: opt this profile into the capstone world
     * — `unit_path` then emits the engine's synthesized checkpoint node per
     * band section (locked until `doneGoals` covers the section), and
     * `capstone_plan`/`capstone_complete` answer. Profiles without it are
     * untouched. */
    capstone?: { doneGoals?: string[] };
  }[];
  installed?: string[];
  /** CONTENT-CONFIRM-001: confirmation marks already on the device, so a
   * journey can see a mark it did NOT give (only the giver's own "Undo"
   * may retract). */
  confirmations?: { profileId: string; packId: string; contentId: string; at: string }[];
  /** Each listed command fails loudly on its FIRST call and answers
   * normally after: for journeys that exercise degraded-read paths. */
  failOnce?: string[];
  /** Each listed command answers 40 ms late on its FIRST call and at
   * once after: for journeys that race a write against a language
   * switch to pin generation-guard behavior. */
  delayOnce?: string[];
  /** FIX-UX-KANJI-PHANTOM-READY-001: each listed command does NOT answer
   * until the journey calls `releaseHeld`. `delayOnce`'s fixed 40 ms timer
   * is outrunnable under full-suite load, so a journey that asserts what
   * the UI shows while a read is in flight needs a window the machine
   * cannot close on its own. */
  holdUntil?: string[];
  /** FIX-ERR-SRS-LOOP-001-2: when set, the writing_submit fake attaches
   * this per-form review OFFER to a graded miss (mirrors
   * WritingGrade.offer). A review card then exists ONLY once the app
   * calls `error_review_accept` with the offer's ledger id — the
   * never-silent rule mirrored from lib.rs. */
  errorOffer?: {
    expected: string;
    produced: string;
    lemma: string;
    error_class: string;
    context_sentence_id: string;
  };
};

export class LearnerEngine {
  /** Every command the app issued, with the payload it sent. */
  readonly calls: Call[] = [];
  /** One frozen identity: `build_identity` is a property of the binary, so
   * every read answers the same value — as it does in the real shell. */
  private readonly identity: BuildIdentity = Object.freeze({
    version: "0.4.0-alpha.1",
    commit: "snapshot",
    dirty: false,
  });
  private readonly profiles = new Map<string, Profile>();
  private readonly installed = new Map<string, InstalledPack>();
  /** The engine's export directory, as a path → bundle-JSON map. */
  private readonly files = new Map<string, string>();
  /** callbackId kept per event-listener id, so unlisten really removes it. */
  private readonly listeners = new Map<number, number>();
  private nextProfile = 1;
  /** U03: the mined partition, mirroring lib.rs — rows carry the exact view
   * fields, and `mine_grade` writes the schedule's due stamp. */
  private mineRows = new Map<
    string,
    {
      id: string;
      surface: string;
      reading: string | null;
      gloss: string | null;
      source_citation: string;
      created_at: string;
      due_at: string | null;
    }[]
  >();
  private nextMine = 1;
  /** WRITE-PRACTICE-001: the free-writing journal, device-level keyed by
   * profile (mirrors the SQLite rows behind `writing_journal_at`), plus
   * the per-profile set of dictionary-known tokens the meters count. */
  private readonly writingJournal = new Map<
    string,
    {
      id: string;
      pack_id: string;
      text: string;
      word_count: number;
      targets_used: number;
      occurred_at: string;
    }[]
  >();
  private readonly writingKnown = new Map<string, Set<string>>();
  private nextWritingJournal = 1;
  /** CONTENT-CONFIRM-001: attributed confirmation marks, mirroring the
   * `content_confirmations` table — one row per (profile, pack, content). */
  private confirmRows: {
    profile_id: string;
    pack_id: string;
    content_id: string;
    at: string;
  }[] = [];
  private nextCallback = 1;
  private nextListener = 1;
  /** FIX-ERR-SRS-LOOP-001-2: the error review loop, mirroring lib.rs.
   * Offers ride verdicts and schedule nothing; `error_review_accept` is
   * the ONLY way a card row appears, the queue answers due cards, and
   * grading advances the due stamp inside the journey's reach. */
  private errorOffers = new Map<
    string,
    {
      expected: string;
      produced: string;
      lemma: string;
      error_class: string;
      context_sentence_id: string;
    }
  >();
  private errorCards = new Map<
    string,
    {
      card_id: string;
      ledger_id: string;
      surface: string;
      lemma: string;
      error_class: string;
      context_sentence_id: string;
      context_text: string | null;
      due_at: string;
    }[]
  >();
  private scenarioErrorOffer: Scenario["errorOffer"];
  private readonly failOnceList: string[] = [];
  private readonly failedOnce = new Set<string>();
  private readonly delayOnceList: string[] = [];
  private readonly delayedOnce = new Set<string>();
  private readonly holdList: string[] = [];
  /** Queued resolvers for held commands, one entry per held call. */
  private readonly held = new Map<string, (() => void)[]>();
  speechModel = "off";
  models: {
    id: string;
    version: string;
    runtime: string;
    license_code: string;
    installed: boolean;
    installable: boolean;
    size_bytes: number;
    role: "recognition" | "synthesis";
  }[] = [
    {
      id: "org.openlanguage.speech.whisper-ggml-tiny",
      version: "1.0.0",
      runtime: "whisper.cpp",
      license_code: "MIT",
      installed: false,
      installable: true,
      size_bytes: 75693226,
      role: "recognition",
    },
  ];

  constructor(scenario: Scenario = {}) {
    this.failOnceList = scenario.failOnce ?? [];
    this.delayOnceList = scenario.delayOnce ?? [];
    this.holdList = scenario.holdUntil ?? [];
    this.scenarioErrorOffer = scenario.errorOffer;
    if (scenario.errorOffer) {
      // The ledger row the verdict's offer points at — the fake's own id,
      // like the engine's per-record mint.
      this.errorOffers.set("err-fake-1", { ...scenario.errorOffer });
    }
    for (const c of scenario.confirmations ?? []) {
      this.confirmRows.push({
        profile_id: c.profileId,
        pack_id: c.packId,
        content_id: c.contentId,
        at: c.at,
      });
    }
    for (const id of scenario.installed ?? []) this.install(id);
    for (const seed of scenario.profiles ?? []) {
      const active = seed.active ?? null;
      const pack = active ? PACKS[active] : undefined;
      this.profiles.set(seed.id, {
        id: seed.id,
        display_name: seed.display_name,
        active,
        installs: active ? [active] : [],
        schedule: seed.schedule
          ? seed.schedule.map((s) => ({ ...s }))
          : pack
            ? pack.schedule.map((s) => ({ ...s }))
            : [],
        budget: 5,
        micEnabled: seed.micEnabled ?? false,
        romaji: "auto",
        kana: seed.kana ?? "off",
        events: seed.events ?? 0,
        goals: seed.goals ?? 2,
        savedWords: seed.savedWords ?? 0,
        unitsDone: new Set(seed.capstone?.doneGoals ?? []),
        capstoneWorld: seed.capstone !== undefined,
        capstoneAttempts: new Map(),
        gradedGroups: new Set(),
        correctContent: new Set(),
      });
      this.nextProfile = Math.max(this.nextProfile, this.profiles.size + 1);
    }
  }

  /** The bridge hands this to `@tauri-apps/api/core`; it records and routes. */
  run(cmd: string, args: Record<string, unknown> = {}): Promise<unknown> {
    this.calls.push({ cmd, args });
    if (this.failOnceList.includes(cmd) && !this.failedOnce.has(cmd)) {
      this.failedOnce.add(cmd);
      throw new Error(`injected failure: ${cmd}`);
    }
    if (this.delayOnceList.includes(cmd) && !this.delayedOnce.has(cmd)) {
      this.delayedOnce.add(cmd);
      const { promise, resolve } = Promise.withResolvers<unknown>();
      // The answer is computed at DISPATCH time and only lands late:
      // the real engine builds a plan from the state the call started
      // against, so a late arrival can carry a superseded snapshot —
      // exactly what generation guards exist to drop.
      const snapshot = this.answer(cmd, args);
      setTimeout(() => resolve(snapshot), 40);
      return promise;
    }
    if (this.holdList.includes(cmd)) {
      // FIX-UX-KANJI-PHANTOM-READY-001: the same dispatch-time snapshot
      // semantics as `delayOnce`, but it waits for `releaseHeld` instead
      // of a timer, so an in-flight assertion cannot be outrun by load.
      const { promise, resolve } = Promise.withResolvers<unknown>();
      const snapshot = this.answer(cmd, args);
      const queue = this.held.get(cmd) ?? [];
      queue.push(() => resolve(snapshot));
      this.held.set(cmd, queue);
      return promise;
    }
    return Promise.resolve(this.answer(cmd, args));
  }

  /** Resolve held commands: the named one, or every held command when
   * called with no argument (FIX-UX-KANJI-PHANTOM-READY-001). */
  releaseHeld(cmd?: string): void {
    for (const key of cmd === undefined ? [...this.held.keys()] : [cmd]) {
      for (const release of this.held.get(key) ?? []) release();
      this.held.delete(key);
    }
  }

  addCallback(callback: (value: unknown) => void, _once = false): number {
    const id = this.nextCallback++;
    this.callbacks.set(id, callback);
    return id;
  }

  private readonly callbacks = new Map<number, (value: unknown) => void>();

  /** Commands the app issued for a learner-facing command (Tauri's own
   * `plugin:*` bookkeeping is in `calls` too, but assertions read this). */
  appCalls(): Call[] {
    return this.calls.filter((c) => !c.cmd.startsWith("plugin:"));
  }

  argsFor(cmd: string): Record<string, unknown> | undefined {
    return this.appCalls().find((c) => c.cmd === cmd)?.args;
  }

  /** The most recent call for a command: a journey that acts twice cares
   * about the second answer. */
  lastArgsFor(cmd: string): Record<string, unknown> | undefined {
    return this.appCalls()
      .filter((c) => c.cmd === cmd)
      .at(-1)?.args;
  }

  private install(packId: string): void {
    const pack = PACKS[packId];
    if (!pack) throw new Error(`no such pack: ${packId}`);
    this.installed.set(packId, {
      pack_id: pack.id,
      version: pack.version,
      display_name: pack.display_name,
      locale: pack.locale,
      trust_state: pack.trust_state,
      rtl: pack.rtl,
      scripts: pack.scripts,
      // SETTINGS-SCOPE-001: the pack's declared settings grants ride the
      // installed-pack view verbatim, exactly like the real host reads them
      // off the manifest.
      settings_capabilities: pack.settings_capabilities,
      // IN-APP-IME-001 phase 2: journey packs declare no input-method map —
      // absent means current behavior, exactly like a pack published
      // before the field existed.
      input_methods: [],
      input_methods_declared: false,
    });
  }

  /** CONTENT-CONFIRM-001: the attribution join, mirroring
   * `content_confirmations()` — display names from the profile records,
   * oldest mark first. */
  private marksFor(packId: string, contentId: string): { display_name: string; at: string }[] {
    return this.confirmRows
      .filter((r) => r.pack_id === packId && r.content_id === contentId)
      .map((r) => ({
        display_name: this.profiles.get(r.profile_id)?.display_name ?? r.profile_id,
        at: r.at,
      }))
      .sort((a, b) => a.at.localeCompare(b.at));
  }

  private profile(id: unknown): Profile {
    const p = this.profiles.get(String(id));
    if (!p) throw new Error(`no such profile: ${String(id)}`);
    return p;
  }

  /** The active pack, or the engine's own absence token — never a guessed id. */
  private activePack(p: Profile): Pack {
    if (!p.active) throw new Error(NO_PACK_TOKEN);
    const pack = PACKS[p.active];
    if (!pack) throw new Error("pack not installed");
    return pack;
  }

  /** A pack by id, with the same loud failure as every other lookup. */
  private packById(packId: string): Pack {
    const pack = PACKS[packId];
    if (!pack) throw new Error(`no such pack: ${packId}`);
    return pack;
  }

  private word(pack: Pack, contentId: string): Word | undefined {
    return pack.words.find((w) => w.id === contentId);
  }

  /** `practice_task`/`practice_submit` for a kanji content id, mirroring lib.rs
   * `kanji_task_build`: the distractors are the other characters' meanings (or
   * readings), never invented filler. */
  private drillTask(
    pack: Pack,
    card: Pack["drills"][number],
    modality: string,
  ): { view: PracticeTaskView; answer: string; choices: string[] } {
    const reading = modality === "orthography-recognition";
    const label = (c: Pack["drills"][number]): string =>
      (reading ? c.readings[0] : c.meanings[0]) ?? c.character;
    const answer = label(card);
    const choices = [
      ...new Set(
        pack.drills
          .filter((c) => c.id !== card.id)
          .map(label)
          .slice(0, 3),
      ),
      answer,
    ];
    return {
      view: {
        item_id: `${card.id}#${modality}`,
        surface: card.character,
        reading: null,
        furigana: null,
        romaji: null,
        faded_by_mastery: false,
        choices,
      },
      answer,
      choices,
    };
  }

  /** CAPSTONE-WIRING-TEST-001: the recall pool of a section, mirroring
   * lib.rs `capstone_pool`: the section's units' content refs that the
   * graded runners serve WITHOUT audio or ASR. In the fixture world those
   * are lexicon words (the recall-meaning runner); the engine's pool also
   * takes orth letters, but no fixture pack ships orth rows, and the
   * mirror does not pretend otherwise. Deduped in schedule order, then
   * the engine's item cap. */
  private capstonePool(p: Profile, pack: Pack, goals: Set<string>): string[] {
    const pool: string[] = [];
    for (const row of p.schedule) {
      if (!goals.has(row.goal)) continue;
      if (pool.includes(row.content_id)) continue;
      if (pack.words.some((w) => w.id === row.content_id)) pool.push(row.content_id);
    }
    return pool.slice(0, CAPSTONE_ITEM_CAP);
  }

  /// The section review plan, mirroring `capstone_plan_at`: every item a
  /// `recall-meaning` over a section word, honest refusals where the
  /// engine refuses (pack not installed, empty pool).
  private capstonePlanFixture(p: Profile, packId: string, band: string): SessionPlan {
    if (!p.active || p.active !== packId) throw "pack not installed";
    const pack = PACKS[packId];
    if (!pack) throw "pack not installed";
    const key = band.trim().toLowerCase() || "other"; // lib.rs band_key
    // Every fixture pack row sits in the on-ramp section — the same fact
    // the unit_path mirror stamps on its nodes. A request for another
    // section honestly finds no pool and refuses like the engine.
    const goals = new Set<string>(key === "on-ramp" ? p.schedule.map((r) => r.goal) : []);
    const pool = this.capstonePool(p, pack, goals);
    if (pool.length === 0) throw "this section has no directly recallable letters or words";
    const items: PlannedItem[] = pool.map((id) => {
      const w = this.word(pack, id)!;
      return {
        item_id: `${id}#recall-meaning`,
        content_id: id,
        modality: "recall-meaning",
        reason: "capstone",
        kind: "review",
        est_seconds: CAPSTONE_ITEM_SECONDS,
        surface: w.surface,
        gloss: w.gloss,
      };
    });
    const total = CAPSTONE_ITEM_SECONDS * items.length;
    return {
      items,
      total_seconds: total,
      budget_minutes: Math.ceil(total / 60),
      seed: 20261123,
      planner_version: "capstone-1",
    };
  }

  /// Mirror of the engine's attempt-grouped evidence write: a graded
  /// practice submit with a session id records its event under attempt
  /// group `<sessionId>:<contentId>` (lib.rs practice_submit_inner), and
  /// `capstone_complete` recounts THOSE groups — never a UI tally. A
  /// standalone activity (no session id) records the plain content event.
  private recordGraded(p: Profile, args: Record<string, unknown>, correct: boolean): void {
    if (!correct) return;
    p.correctContent.add(String(args.contentId));
    if (typeof args.sessionId === "string") {
      p.gradedGroups.add(`${args.sessionId}:${String(args.contentId)}`);
    }
  }

  private plan(p: Profile, minutes = p.budget): SessionPlan {
    const pack = p.active ? PACKS[p.active] : undefined;
    const items: PlannedItem[] = p.schedule.map((s) => {
      const w = pack ? this.word(pack, s.content_id) : undefined;
      // lib.rs `build_plan_view` fills display info from lexicon AND pack
      // sentences; the RU fixture's rows are sentences.
      const sentence = pack && !w ? pack.sentences.find((x) => x.id === s.content_id) : undefined;
      return {
        item_id: `${s.content_id}#${s.modality}`,
        content_id: s.content_id,
        modality: s.modality,
        reason: s.reason,
        kind: s.kind,
        est_seconds: s.est_seconds,
        surface: w?.surface ?? sentence?.text ?? null,
        gloss: w?.gloss ?? sentence?.gloss ?? null,
      };
    });
    return {
      items,
      total_seconds: items.reduce((n, i) => n + (i.est_seconds ?? 0), 0),
      budget_minutes: minutes,
      seed: 20261014,
      planner_version: "session-planner-0.1.0",
    };
  }

  private nextGoal(p: Profile): NextGoalView | null {
    const pack = p.active ? PACKS[p.active] : undefined;
    if (!pack) return null;
    return {
      pack_id: pack.id,
      goal_id: `${pack.id}.goal.greetings`,
      description: "Greet someone and say who you are",
      band: "on-ramp",
    };
  }

  private claims(): PackClaims[] {
    return [...this.installed.values()].map((i) => {
      const pack = PACKS[i.pack_id]!;
      return {
        pack_id: pack.id,
        version: pack.version,
        trust_state: pack.trust_state,
        counts: {
          units: pack.words.length,
          goals: 2,
          assessments: 1,
          lexicon: pack.words.length,
          sentences: pack.sentences.length,
          grammar: 0,
          orthography: pack.kanji ? 4 : 0,
          kanji: pack.kanji ? 12 : 0,
          phonological_contrasts: pack.contrast ? 1 : 0,
          stories: 0,
        },
        postures: [{ kind: "lexicon", posture: "draft", count: pack.words.length }],
        provenance: [
          {
            id: "edrdg",
            title: "EDRDG word list",
            url: "https://example.invalid/edrdg",
            license: "CC-BY-SA-4.0",
            access: "2026-10-01",
          },
        ],
      };
    });
  }

  private answer(cmd: string, args: Record<string, unknown>): unknown {
    switch (cmd) {
      case "app_mode":
        return { smoke: false };
      case "build_identity":
        return this.identity;
      case "privacy_notice":
        return {
          title: "Your data stays on this device",
          points: [
            "Everything runs locally unless you enable an online provider.",
            "No account is required; profiles live on this device.",
          ],
        };
      case "list_profiles":
        // UI-HYGIENE-001: the chooser wire carries the same state the real
        // engine fills — studied pack, due count, last-practised stamp — so
        // journey fixtures exercise the cards the learner actually sees.
        return [...this.profiles.values()].map((p) => {
          const firstPack = p.installs[0];
          return {
            id: p.id,
            display_name: p.display_name,
            pack: firstPack ? (this.installed.get(firstPack)?.display_name ?? null) : null,
            band: null,
            due_count: p.installs.length ? p.schedule.length : null,
            last_studied: p.events ? new Date(Date.now() - 2 * 86_400_000).toISOString() : null,
            hidden: false,
          };
        }) satisfies ProfileSummary[];
      case "create_profile": {
        const id = `profile-${this.nextProfile++}`;
        this.profiles.set(id, {
          id,
          display_name: String(args.displayName ?? ""),
          active: null,
          installs: [],
          schedule: [],
          budget: 5,
          micEnabled: false,
          romaji: "auto",
          kana: "off",
          events: 0,
          goals: 2,
          savedWords: 0,
          unitsDone: new Set(),
          capstoneWorld: false,
          capstoneAttempts: new Map(),
          gradedGroups: new Set(),
          correctContent: new Set(),
        });
        const p = this.profiles.get(id)!;
        return { id: p.id, display_name: p.display_name };
      }
      case "resume_profile": {
        const p = this.profile(args.profileId);
        return { id: p.id, display_name: p.display_name };
      }
      case "available_packs":
        return Object.values(PACKS).map((pack): PackCandidate => ({
          pack_id: pack.id,
          display_name: pack.display_name,
          locale: pack.locale,
          maturity: pack.maturity,
          rtl: pack.rtl,
        }));
      case "installed_packs":
        return [...this.installed.values()];
      case "install_pack":
      case "install_catalog_pack":
        this.install(String(args.packId));
        return null;
      case "pack_claims":
        return this.claims();
      case "catalog_packs":
        return {
          status: "live",
          entries: Object.values(PACKS).map((pack): CatalogEntry => ({
            pack_id: pack.id,
            version: pack.version,
            display_name: pack.display_name,
            locale: pack.locale,
            author: "community",
            license: "CC-BY-SA-4.0",
            review_status: "community",
            min_sdk_version: "0.1.0",
            size_bytes: 4_000_000,
            installed_version: this.installed.get(pack.id)?.version ?? null,
          })),
        };
      case "complete_onboarding": {
        const p = this.profile(args.profileId);
        const packId = args.packId ? String(args.packId) : null;
        p.active = packId;
        p.installs = packId ? [packId] : [];
        p.schedule = packId && PACKS[packId] ? PACKS[packId].schedule.map((s) => ({ ...s })) : [];
        p.micEnabled = Boolean(args.micEnabled);
        return null;
      }
      case "home_state": {
        const p = this.profile(args.profileId);
        return { display_name: p.display_name, plan: this.plan(p), next_goal: this.nextGoal(p) };
      }
      case "first_run_steps": {
        const p = this.profile(args.profileId);
        const pack = p.active ? PACKS[p.active] : undefined;
        if (!pack) return [];
        return pack.schedule.slice(0, 3).map((s): FirstRunStep => ({
          kind: s.kind,
          label:
            this.word(pack, s.content_id)?.gloss ??
            pack.sentences.find((x) => x.id === s.content_id)?.gloss ??
            s.content_id,
          content_id: s.content_id,
          goal_id: `${pack.id}.goal.${s.goal}`,
        }));
      }
      case "unit_path": {
        // PATH-VIEW-001: mirror of `unit_path_at` for the fake world — one
        // node per goal the pack's schedule sequences (curriculum order),
        // `current` from the same plan rows the Today card shows. The
        // fixture profiles carry no per-content mastery ledger, so nothing
        // is `done`: exactly the attendance-vs-done honesty the red test
        // pins on the Rust side.
        const p = this.profile(args.profileId);
        const pack = p.active ? PACKS[p.active] : undefined;
        if (!pack) return [];
        const plan = this.plan(p);
        const introRefs = new Set(
          plan.items.filter((i) => i.kind === "introduction").map((i) => i.content_id),
        );
        const planRefs = new Set(plan.items.map((i) => i.content_id));
        const currentPool = introRefs.size > 0 ? introRefs : planRefs;
        const units: { goal: string; refs: Set<string> }[] = [];
        for (const s of p.schedule) {
          const last = units[units.length - 1];
          if (last && last.goal === s.goal) last.refs.add(s.content_id);
          else units.push({ goal: s.goal, refs: new Set([s.content_id]) });
        }
        // (Local element type mirrors home's UnitPathNode with `kind`
        // optional: the fixture's unit nodes pre-date PATH-NODE-TYPES-001
        // and carry no kind; the capstone node does, as the engine's does.)
        const nodes: Array<{
          pack_id: string;
          unit_id: string;
          title: string;
          summary: string;
          band: string | null;
          kind?: string;
          locked: boolean;
          done: boolean;
          current: boolean;
          review_due: boolean;
          due_count: number;
          in_progress: boolean;
          refs_done: number;
          refs_total: number;
          unlock_hint: string | null;
        }> = units.map((u) => ({
          pack_id: pack.id,
          unit_id: `${pack.id}.unit.${u.goal}`,
          title: `${u.goal.replace(/-/g, " ")} unit`,
          summary: "",
          band: "on-ramp" as string | null,
          locked: false,
          done: p.unitsDone.has(u.goal),
          current: [...u.refs].some((r) => currentPool.has(r)),
          review_due: false,
          due_count: 0,
          // PATH-VISUAL-001: the fixture world carries no mastery ledger
          // and no encounter rows, so no unit is started — the mirror
          // answers these fields honestly, not by invention.
          in_progress: false,
          refs_done: 0,
          refs_total: u.refs.size,
          unlock_hint: null as string | null,
        }));
        if (p.capstoneWorld) {
          // CAPSTONE-WIRING-TEST-001: mirror of the engine's capstone
          // emission (`unit_path_at`): ONE checkpoint node per band section,
          // emitted AFTER the section's real units — the market's
          // Checkpoint position. The id is the reserved engine shape
          // `capstone.<pack>.<band key>` (lib.rs band_key: trim+lowercase,
          // `other` when no band). Locked until every unit is done, done
          // only on a PASSED recorded attempt, in-progress after an
          // unpassed one, and NO node at all when the section's pool is
          // empty — an empty checkpoint would be decoration, not pedagogy.
          const sections = new Map<string, { band: string; goals: Set<string> }>();
          for (const u of units) {
            // The fixture mirror puts every pack row in the on-ramp band
            // (see the band line above), so that is the section these
            // goals form — the same band_key derivation lib.rs uses.
            const band = "on-ramp";
            const key = band.trim().toLowerCase() || "other";
            const sec = sections.get(key) ?? { band, goals: new Set<string>() };
            sec.goals.add(u.goal);
            sections.set(key, sec);
          }
          for (const [key, sec] of sections) {
            const pool = this.capstonePool(p, pack, sec.goals);
            if (pool.length === 0) continue;
            const attempt = p.capstoneAttempts.get(key);
            const locked = units.some((u) => sec.goals.has(u.goal) && !p.unitsDone.has(u.goal));
            nodes.push({
              pack_id: pack.id,
              unit_id: `capstone.${pack.id}.${key}`,
              title: "Section review",
              summary: "Mixed recall of the letters and words of this section.",
              band: sec.band as string | null,
              kind: "capstone",
              locked,
              done: attempt?.passed ?? false,
              current: false,
              review_due: false,
              due_count: 0,
              in_progress: attempt !== undefined && !attempt.passed,
              refs_done: pool.filter((id) => p.correctContent.has(id)).length,
              refs_total: pool.length,
              unlock_hint: locked ? "finish this section's units first" : null,
            });
          }
        }
        return nodes;
      }
      case "capstone_plan": {
        // CAPSTONE-WIRING-TEST-001: mirror of `capstone_plan_at` — the
        // section's mixed-recall plan in the SAME SessionPlan shape the
        // plan session rides (that is the whole point: the existing
        // runner serves the capstone with zero new UI machinery). Reason
        // "capstone", kind "review", the engine's own per-item seconds
        // and item cap.
        const p = this.profile(args.profileId);
        return this.capstonePlanFixture(p, String(args.packId), String(args.band));
      }
      case "capstone_complete": {
        // Mirror of `capstone_complete_at`: re-derive the selection, count
        // the attempt-grouped Correct evidence rows the submit path
        // already wrote, and record the attempt — pass OR fail, honestly.
        // The app's own tallies are never trusted. Only a COMPLETED
        // session lands here; stopping mid-review never calls this and so
        // records nothing.
        const p = this.profile(args.profileId);
        const plan = this.capstonePlanFixture(p, String(args.packId), String(args.band));
        const sid = String(args.sessionId);
        const correct = plan.items.filter((i) =>
          p.gradedGroups.has(`${sid}:${i.content_id}`),
        ).length;
        const items = plan.items.length;
        // lib.rs `capstone_passes` mirrored: a pool of four or more needs
        // 80 percent recalled; a smaller pool needs a clean sweep.
        const passed = items >= 4 ? correct * 5 >= items * 4 : correct === items;
        p.capstoneAttempts.set(String(args.band).trim().toLowerCase() || "other", { passed });
        return { passed, items, correct };
      }
      case "learning_facts": {
        // WARM-MOMENTS-001: mirror of `learning_facts_at` for the fixture
        // world — the fake keeps an event counter, not a date ledger, so it
        // claims at most the one day its scripted session represents; the
        // fixture path reports no unit done, so units_done stays 0. An
        // honest mirror, never an invented number.
        const p = this.profile(args.profileId);
        return { days_active: p.events > 0 ? 1 : 0, units_done: 0 };
      }
      case "current_offer": {
        // PATH-WHATSNEXT-001: mirror of the engine's single-answer rule for
        // the fake world — a due review first, else the plan's first
        // introduction step mapped to its unit. Fixture profiles carry no
        // due scheduler rows, so they honestly answer "introduction".
        const nodes = (this.answer("unit_path", args) as {
          unit_id: string;
          title: string;
          review_due: boolean;
        }[])!;
        const dueTotal = nodes.reduce((a, n) => a + (n.review_due ? 1 : 0), 0);
        const review = nodes.find((n) => n.review_due);
        if (review)
          return {
            kind: "review",
            unit_id: review.unit_id,
            title: review.title,
            minutes: 5,
            total_due: dueTotal,
          };
        const p = this.profile(args.profileId);
        const plan = this.plan(p);
        const intro = plan.items.find((i) => i.kind === "introduction");
        if (!intro || !p.active) return null;
        // The unit owning this content is the schedule row carrying it —
        // the SAME derivation unit_path renders, so the pin always names a
        // node that exists. No owner node: abstain, never invent one.
        const row = p.schedule.find((s) => s.content_id === intro.content_id);
        if (!row) return null;
        const owner = nodes.find((n) => n.unit_id === `${p.active}.unit.${row.goal}`);
        if (!owner) return null;
        return {
          kind: "introduction",
          unit_id: owner.unit_id,
          title: owner.title,
          minutes: 3,
          total_due: 0,
        };
      }
      case "world_state":
        return [
          {
            id: "cafe",
            display_name: "Café",
            unlocked: false,
            missing: [
              {
                target: "ja.lex.demo.konnichiwa",
                modality: "production-speaking",
                label: "こんにちは",
              },
            ],
          },
        ] satisfies WorldEnvironment[];
      case "memory_stats":
        // PROGRESS-STATS-001: the fake's own scheduler/evidence answer.
        return {
          due_today: 2,
          est_minutes: 1,
          band_retention: [
            { band: "on-ramp", retention_pct: 62, scheduled_items: 4 },
            { band: "a1", retention_pct: null, scheduled_items: 0 },
          ],
          activity_days: [{ date: "2026-11-20", events: 3 }],
        } satisfies MemoryStats;
      case "display_settings": {
        this.profile(args.profileId); // unknown profile fails loudly
        // No fixture reading carries U+0301, so the answer is honest for the
        // content this pack ships: `auto` renders readings plainly.
        return { stress_mode: "auto", pack_has_stress: false } satisfies DisplaySettingsView;
      }
      case "get_microphone_enabled":
        return this.profile(args.profileId).micEnabled;
      case "set_microphone_enabled": {
        const p = this.profile(args.profileId);
        p.micEnabled = Boolean(args.enabled);
        return p.micEnabled;
      }
      case "get_microphone_device":
      case "get_playback_device":
        return null;
      case "get_romaji_mode":
        return this.profile(args.profileId).romaji;
      case "get_kana_keyboard":
        return this.profile(args.profileId).kana;
      case "set_kana_keyboard": {
        const p = this.profile(args.profileId);
        const mode = String(args.mode);
        if (mode !== "off" && mode !== "romaji-kana")
          throw "kana-keyboard must be off or romaji-kana";
        p.kana = mode as KanaKeyboardMode;
        return p.kana;
      }
      case "active_pack": {
        const p = this.profile(args.profileId);
        return p.active ? [p.active] : [];
      }
      case "story_list": {
        const p = this.profile(args.profileId);
        if (p.active !== JA) return [];
        return [
          {
            id: JA_STORY.id,
            title: JA_STORY.title,
            description: JA_STORY.description,
            status: JA_STORY.status,
            sentence_count: JA_STORY.sentences.length,
          },
        ];
      }
      case "story_view": {
        const p = this.profile(args.profileId);
        const packId = p.active;
        if (packId !== JA || String(args.storyId) !== JA_STORY.id) {
          throw "story not found";
        }
        // One attribution read for every content id the view renders,
        // exactly as `story_view_at` does: sentences plus their looked-up
        // lexicon rows. Absent key = nobody has confirmed it.
        const confirmations: Record<string, { display_name: string; at: string }[]> = {};
        for (const id of [
          ...JA_STORY.sentences.map((s) => s.content_id),
          ...JA_STORY.sentences.flatMap((s) => s.known.map((w) => w.id)),
        ]) {
          const marks = this.marksFor(packId, id);
          if (marks.length > 0) confirmations[id] = marks;
        }
        return {
          id: JA_STORY.id,
          title: JA_STORY.title,
          status: JA_STORY.status,
          sentences: JA_STORY.sentences.map((s) => ({
            ...s,
            known: s.known.map((w) => ({ ...w })),
          })),
          confirmations,
        };
      }
      case "story_audio":
        // The fixture story ships no media: the honest engine miss, the
        // same one a pack without the asset takes (MEDIA_MISSING_CODE).
        throw "media-asset-missing: This pack does not ship audio for this item, and the app never synthesizes speech, so there is nothing to play.";
      // READER-FLOW-001 wire mirror. `word_card` resolves the norm-token
      // against the story's pack lexicon rows (mirroring the engine's
      // norm(entry.surface) == norm(token) match; the RU lemmas-table leg
      // is a pack sidecar the ja fixture does not carry), answering the
      // exact WordCardView shape. No row => in_pack false and everything
      // else null — the frontend's honest "not in your pack yet" card.
      case "word_card": {
        const p = this.profile(args.profileId);
        if (p.active !== JA || String(args.sentenceId) === "") throw "story not found";
        const sentence = JA_STORY.sentences.find((s) => s.content_id === String(args.sentenceId));
        if (!sentence) throw "story not found";
        const query = normWireToken(String(args.token));
        const hit = sentence.known.find((w) => normWireToken(w.surface) === query);
        if (!hit) {
          return {
            query,
            lemma: null,
            surface: null,
            reading: null,
            gloss: null,
            status: null,
            in_pack: false,
            aux_word: null,
            aux_gloss: null,
            aux_pos: null,
            aux_source: null,
          };
        }
        return {
          query,
          lemma: null,
          surface: hit.surface,
          reading: hit.reading,
          gloss: hit.gloss,
          status: hit.status,
          in_pack: true,
          aux_word: null,
          aux_gloss: null,
          aux_pos: null,
          aux_source: null,
        };
      }
      case "story_word_audio":
        // The fixture story ships no media at all, so there is no sentence
        // clip to slice a word from — the same honest miss `story_audio`
        // takes, and the frontend renders no Play button rather than
        // guessing audio.
        throw "word-audio-missing: This pack does not ship audio for this word, and the app never synthesizes speech, so there is nothing to play.";
      case "content_confirm": {
        const p = this.profile(args.profileId);
        if (!p.active) {
          throw "no active language pack — confirm content inside a pack you have installed";
        }
        const contentId = String(args.contentId);
        const exists = this.confirmRows.some(
          (r) => r.profile_id === p.id && r.pack_id === p.active && r.content_id === contentId,
        );
        if (!exists) {
          this.confirmRows.push({
            profile_id: p.id,
            pack_id: p.active,
            content_id: contentId,
            at: new Date().toISOString(),
          });
        }
        return { content_id: contentId, confirmed_by: this.marksFor(p.active, contentId) };
      }
      case "content_unconfirm": {
        const p = this.profile(args.profileId);
        if (!p.active) {
          throw "no active language pack — confirm content inside a pack you have installed";
        }
        const contentId = String(args.contentId);
        // Only the giver's own mark is ever touched.
        this.confirmRows = this.confirmRows.filter(
          (r) => !(r.profile_id === p.id && r.pack_id === p.active && r.content_id === contentId),
        );
        return { content_id: contentId, confirmed_by: this.marksFor(p.active, contentId) };
      }
      case "switch_pack": {
        const p = this.profile(args.profileId);
        const packId = String(args.packId);
        if (!this.installed.has(packId)) throw new Error("pack not installed");
        p.active = packId;
        if (!p.installs.includes(packId)) p.installs.push(packId);
        p.schedule = this.packById(packId).schedule.map((s) => ({ ...s }));
        return null;
      }
      case "practice_plan": {
        // lib.rs `change_budget` semantics: the engine rebuilds the plan
        // around the new budget and only then is the optimistic value
        // real.
        const p = this.profile(String(args.profileId));
        const minutes = Number(args.minutes);
        p.budget = minutes;
        return this.plan(p, minutes);
      }
      case "mine_add": {
        const p = this.profile(args.profileId);
        const rows = this.mineRows.get(p.id) ?? [];
        const surface = String(args.surface).trim();
        const kept = rows.find((r) => r.surface === surface);
        if (kept) {
          // K-61: a repeat mine keeps the original row and its history.
          return { id: kept.id, was_new: false };
        }
        const row = {
          id: `mine-${this.nextMine++}`,
          surface,
          reading: (args.reading as string | null) ?? null,
          gloss: (args.gloss as string | null) ?? null,
          source_citation: String(args.sourceCitation),
          created_at: new Date().toISOString(),
          due_at: null,
        };
        this.mineRows.set(p.id, [...rows, row]);
        return { id: row.id, was_new: true };
      }
      case "mine_list": {
        const p = this.profile(args.profileId);
        return (this.mineRows.get(p.id) ?? []).map((r) => ({ ...r }));
      }
      case "mine_new": {
        const p = this.profile(args.profileId);
        return (this.mineRows.get(p.id) ?? [])
          .filter((r) => r.due_at === null)
          .map((r) => ({ ...r }));
      }
      case "mine_due": {
        const p = this.profile(args.profileId);
        const now = new Date().toISOString();
        return (this.mineRows.get(p.id) ?? [])
          .filter((r) => r.due_at !== null && r.due_at <= now)
          .map((r) => ({ ...r }));
      }
      case "mine_grade": {
        const p = this.profile(args.profileId);
        const row = (this.mineRows.get(p.id) ?? []).find((r) => r.id === String(args.itemId));
        if (!row) throw new Error("not a mined item id");
        // lib.rs seeds the first schedule on the very first grade and
        // returns the new due stamp. The fake schedules within the
        // journey's reach (~150 ms) instead of days ahead — the UI must
        // still never read due-ness from anything but `mine_due`.
        row.due_at = new Date(Date.now() + (args.again ? 60 : 150)).toISOString();
        return row.due_at;
      }
      case "mine_remove": {
        const p = this.profile(args.profileId);
        const rows = this.mineRows.get(p.id) ?? [];
        this.mineRows.set(
          p.id,
          rows.filter((r) => r.id !== String(args.itemId)),
        );
        return true;
      }
      case "error_review_accept": {
        const p = this.profile(args.profileId);
        const ledgerId = String(args.ledgerId);
        const offer = this.errorOffers.get(ledgerId);
        // lib.rs `error_review_accept_at`: an offer with no ledger row is
        // refused, and this is the ONLY path that creates a card.
        if (!offer) throw new Error("unknown error offer");
        const cards = this.errorCards.get(p.id) ?? [];
        const existing = cards.find((c) => c.ledger_id === ledgerId);
        if (existing) return { ...existing }; // repeat accept keeps the original
        const card = {
          card_id: `errcard-${ledgerId}`,
          ledger_id: ledgerId,
          // lib.rs stores the expected form as the card's drilled surface.
          surface: offer.expected,
          lemma: offer.lemma,
          error_class: offer.error_class,
          context_sentence_id: offer.context_sentence_id,
          // lib.rs resolves the context id through the pack, and a
          // sentence-origin context contains the drilled form; the panel
          // blanks it before reveal, so mirror that shape here.
          context_text: `${offer.expected} — контекст ${offer.context_sentence_id}`,
          // The accept's initial Good grade schedules ahead; inside the
          // journey's reach the fake answers due in 150 ms, mirroring the
          // mine fake's measured liberty.
          due_at: new Date(Date.now() + 150).toISOString(),
        };
        this.errorCards.set(p.id, [...cards, card]);
        return { ...card };
      }
      case "error_review_queue": {
        const p = this.profile(args.profileId);
        const now = new Date().toISOString();
        return (this.errorCards.get(p.id) ?? [])
          .filter((c) => c.due_at <= now)
          .map((c) => ({ ...c }));
      }
      case "error_review_grade": {
        const p = this.profile(args.profileId);
        const cards = this.errorCards.get(p.id) ?? [];
        const card = cards.find((c) => c.card_id === String(args.cardId));
        if (!card) throw new Error("not an error review card");
        card.due_at = new Date(Date.now() + (args.again ? 60 : 150)).toISOString();
        return card.due_at;
      }
      case "kanji_available":
        return this.activePack(this.profile(args.profileId)).kanji;
      case "kanji_list":
        // Exactly the card the engine sends (lib.rs `KanjiCard`), so a fixture
        // field the engine withholds cannot leak into what the drill reads.
        return this.activePack(this.profile(args.profileId)).drills.map((c) => ({
          id: c.id,
          character: c.character,
          radicals: c.radicals,
          mnemonic: c.mnemonic,
          status: c.status,
          meaning_due: null,
          reading_due: null,
        }));
      case "pronunciation_demo":
        return PACKS[String(args.packId)]?.contrast ?? this.demofail();
      case "available_models":
        return this.models;
      case "get_speech_model":
        return this.speechModel;
      case "recommended_speech_model":
        return {
          cores: 8,
          total_ram_mb: 16384,
          tier: "typical",
          recommended_model: "org.openlanguage.speech.whisper-ggml-base",
        } satisfies DeviceTier;
      case "aligner_status":
        return {
          available: false,
          source: null,
          runtime_version: null,
          requires_cpu: null,
          reason: "no-recognition-runtime",
        } satisfies AlignerStatus;
      case "lesson_plan": {
        const pack = this.activePack(this.profile(args.profileId));
        // RU-MODALITY-PRACTICE-001 / UPPERBAND-TASK-JOURNEYS-001: a pack
        // that authored units hands back the FIRST unit whose stage
        // content declares the asked content id — the same
        // first-declaring resolution `lesson_plan_at` performs over the
        // pack's units in lib.rs — every stage carrying the runner key the
        // engine's `activity_runner` computes for its declared pair, and
        // no runner key (absent, as `skip_serializing_if` drops the
        // engine's None) only for a pair nothing executes. Only when no
        // authored unit declares the content does the word-shaped answer
        // run.
        const lesson = pack.lessons.find((l) =>
          l.stages.some((stage) =>
            stage.content.some((c) => c.content_id === String(args.contentId)),
          ),
        );
        if (lesson) return lesson;
        const w = this.word(pack, String(args.contentId));
        if (!w) return null;
        return {
          unit_id: `${pack.id}.unit.greetings`,
          goal_id: `${pack.id}.goal.greetings`,
          title: "First meeting",
          summary: "Greet someone and say who you are.",
          stages: [
            {
              activity_id: `${pack.id}.act.encounter`,
              activity_type: "present",
              stage_kind: "encounter",
              modality: w.id,
              support_level: 3,
              scenario_id: null,
              content: [
                {
                  content_id: w.id,
                  kind: "lexicon",
                  display: w.surface,
                  reading: w.reading,
                  gloss: w.gloss,
                  explanation: null,
                },
              ],
            },
          ],
        } satisfies LessonPlan;
      }
      case "practice_task": {
        const pack = this.activePack(this.profile(args.profileId));
        const drill = pack.drills.find((c) => c.id === String(args.contentId));
        if (drill) return this.drillTask(pack, drill, String(args.modality)).view;
        const modality = String(args.modality);
        // RU-MODALITY-PRACTICE-001: the sentence runners, mirroring
        // `practice_build` — production-speaking is the guided sentence card
        // (`mode: "guided"`, nothing to submit), production-writing types a
        // cloze with the pack-declared target blanked, comprehension-
        // listening hides the transcript and answers in the pack's glosses.
        // A scored task carries no `mode` key at all, exactly as
        // `skip_serializing_if` drops the engine's None.
        const sentence = pack.sentences.find((s) => s.id === String(args.contentId));
        if (sentence) {
          if (modality === "production-speaking")
            return {
              item_id: `${sentence.id}#production-speaking`,
              surface: sentence.text,
              reading: sentence.reading,
              furigana: null,
              romaji: null,
              faded_by_mastery: false,
              choices: [],
              typed: false,
              mode: "guided",
            } satisfies PracticeTaskView;
          if (modality === "production-writing") {
            const target = pack.clozeTargets[sentence.id]?.[0];
            if (!target) throw "no practice runner for this activity yet";
            return {
              item_id: `${sentence.id}#production-writing`,
              surface: sentence.text.replace(target, "______"),
              reading: null,
              furigana: null,
              romaji: null,
              faded_by_mastery: false,
              choices: [],
              typed: true,
            } satisfies PracticeTaskView;
          }
          if (modality === "comprehension-listening")
            return {
              item_id: `${sentence.id}#comprehension-listening`,
              surface: null,
              reading: null,
              furigana: null,
              romaji: null,
              faded_by_mastery: false,
              choices: pack.sentences.map((s) => s.gloss),
              typed: false,
            } satisfies PracticeTaskView;
          // A whitelisted dimension over content it cannot serve stays the
          // engine's honest refusal, not a stand-in task.
          throw "no practice runner for this activity yet";
        }
        const w = this.word(pack, String(args.contentId));
        if (!w) throw new Error(`no such content: ${String(args.contentId)}`);
        // Speaking over a lexicon word keeps lib.rs `speaking_sentence_task_build`'s
        // refusal: only a pack sentence is servable.
        if (modality === "production-speaking") throw "no practice runner for this activity yet";
        return {
          item_id: `${w.id}#${String(args.modality)}`,
          surface: w.surface,
          reading: w.reading,
          furigana: null,
          romaji: null,
          faded_by_mastery: false,
          choices: w.choices,
        } satisfies PracticeTaskView;
      }
      case "practice_submit": {
        const p = this.profile(args.profileId);
        const pack = this.activePack(p);
        const modality = String(args.modality);
        // RU-MODALITY-PRACTICE-001 / ADR-0017 decision 1: mirrors
        // `practice_submit_inner` — a speaking attempt is refused before any
        // task is built, so no evidence or scheduler row can exist, whatever
        // the caller's modality string claims.
        if (modality === "production-speaking") throw "speaking attempts are never scored";
        const contentId = String(args.contentId);
        const sentence = pack.sentences.find((s) => s.id === contentId);
        if (sentence && modality === "comprehension-listening") {
          const choices = pack.sentences.map((s) => s.gloss);
          const index = Number(args.choiceIndex ?? 0);
          p.events += 1;
          const verdict = {
            correct: choices[index] === sentence.gloss,
            correct_choice: sentence.gloss,
          };
          this.recordGraded(p, args, verdict.correct);
          return verdict;
        }
        if (sentence && modality === "production-writing") {
          // Typed grading is exact-match on the trimmed target; the expected
          // string never travels with the task.
          const target = pack.clozeTargets[contentId]?.[0] ?? "";
          p.events += 1;
          const verdict = {
            correct: String(args.answer ?? "").trim() === target,
            correct_choice: target,
          };
          this.recordGraded(p, args, verdict.correct);
          return verdict;
        }
        // A kanji id grades against the other characters' meanings/readings,
        // the same choice pool `kanji_task_build` builds.
        const drill = pack.drills.find((c) => c.id === String(args.contentId));
        if (drill) {
          const task = this.drillTask(pack, drill, String(args.modality));
          const index = Number(args.choiceIndex ?? 0);
          p.events += 1;
          const verdict = {
            correct: task.choices[index] === task.answer,
            correct_choice: task.answer,
          };
          this.recordGraded(p, args, verdict.correct);
          return verdict;
        }
        const w = this.word(pack, String(args.contentId));
        const index = Number(args.choiceIndex ?? 0);
        const correct = w?.answer === index;
        p.events += 1;
        const verdict = { correct, correct_choice: w ? w.choices[w.answer] : "" };
        this.recordGraded(p, args, verdict.correct);
        return verdict;
      }
      case "placement_plan": {
        const pack = this.activePack(this.profile(args.profileId));
        return pack.id === RU ? RU_PLACEMENT_PLAN : [];
      }
      case "placement_coverage": {
        // U05: every declared rubric, planned or not, with the engine's own
        // reason strings — the frontend renders these, never a paraphrase.
        const pack = this.activePack(this.profile(args.profileId));
        return pack.id === RU ? RU_PLACEMENT_COVERAGE : [];
      }
      case "placement_submit": {
        const p = this.profile(args.profileId);
        const pack = this.activePack(p);
        // lib.rs `placement_submit`: diagnostic evidence tagged Diagnostic
        // natively; the verdict shape matches `practice_submit`.
        const w = this.word(pack, String(args.contentId));
        const index = Number(args.choiceIndex ?? 0);
        p.events += 1;
        return { correct: w?.answer === index, correct_choice: w ? w.choices[w.answer] : "" };
      }
      case "progress_summary": {
        const p = this.profile(args.profileId);
        const pack = this.activePack(p);
        // The same row shape the engine sends (lib.rs `progress_summary`): one
        // row per scheduled item's dimension, with the scheduler's own
        // `needs_refresh` flag. The due review row is flagged as fading so the
        // Progress page has a real change signal to report, not a made-up one.
        return pack.schedule.map((s, i) => ({
          content_id: s.content_id,
          dimension: s.modality,
          state: s.kind === "introduction" ? "unseen" : "independent",
          confidence: s.kind === "introduction" ? 0 : 0.8,
          needs_refresh: s.reason === "due-review" && i === 1,
        }));
      }
      case "goal_map": {
        const p = this.profile(args.profileId);
        const pack = this.activePack(p);
        // One card per goal the pack's own schedule names, in the engine's
        // `GoalMapView` shape. Descriptions are pack display strings; the
        // per-modality state is the fake's capability answer for that goal.
        const text: Record<string, string> = {
          greetings: "Greet someone and say who you are",
          family: "Talk about family",
        };
        const names = [...new Set(pack.schedule.map((s) => s.goal))];
        return names.map((goal) => {
          const dims = pack.schedule.filter((s) => s.goal === goal);
          const reached = dims.some((s) => s.kind !== "introduction");
          return {
            pack_id: pack.id,
            id: `${pack.id}.goal.${goal}`,
            description: text[goal] ?? goal,
            band: "on-ramp",
            review_status: "draft",
            modalities: dims.map((s) => s.modality),
            assessed: reached,
            locked: false,
            prerequisites: [],
            dimensions: dims.map((s) => ({
              modality: s.modality,
              state: reached ? "independent" : "unseen",
              concepts_total: dims.length,
              concepts_seen: reached ? dims.length : 0,
              exemplar: reached ? (s.content_id ?? null) : null,
              best_state: reached ? "independent" : "unseen",
              progress_pct: reached ? 60 : 0,
            })),
          };
        });
      }
      case "writing_task": {
        const pack = this.activePack(this.profile(args.profileId));
        return pack.writing;
      }
      case "writing_submit": {
        const p = this.profile(args.profileId);
        const pack = this.activePack(p);
        const expected = pack.writing.answer_reading;
        const correct = String(args.answer ?? "").trim() === expected;
        p.events += 1;
        // crates/activity/src/writing.rs WritingGrade: the expected form
        // travels with the verdict, never with the task.
        // FIX-ERR-SRS-LOOP-001-2: a seeded offer rides a MISS only (the
        // real engine offers on classified misses, never on correct
        // answers), and riding costs nothing — scheduling needs accept.
        if (!correct && this.scenarioErrorOffer) {
          return {
            correct,
            matched_variant: false,
            expected,
            offer: { ledger_id: "err-fake-1", ...this.scenarioErrorOffer },
          };
        }
        return { correct, matched_variant: false, expected };
      }
      case "dictation_target": {
        const pack = PACKS[String(args.packId)] ?? this.demofail();
        return pack.sentences[Number(args.offset) % pack.sentences.length];
      }
      // WRITE-PRACTICE-001: the free-writing family. The journal lives on
      // the ENGINE (device-level, like profiles.db), never in a component —
      // switching profiles and back must show the same rows, exactly like
      // the SQLite store behind `writing_journal_at` in lib.rs.
      case "writing_prompt": {
        const fixture = String(args.packId) === JA ? JA_FIXTURE_WRITING : RU_FIXTURE_WRITING;
        const offset = Number(args.offset ?? 0);
        const start = offset % fixture.targets.length;
        return {
          targets: fixture.targets
            .map((_, i) => fixture.targets[(start + i) % fixture.targets.length])
            .slice(0, Math.min(10, fixture.targets.length)),
          cue: fixture.cues[offset % fixture.cues.length],
        };
      }
      case "writing_check": {
        const attempt = (args.attempt ?? {}) as {
          pack_id: string;
          profile_id: string;
          targets?: string[];
          text: string;
        };
        const fixture = attempt.pack_id === JA ? JA_FIXTURE_WRITING : RU_FIXTURE_WRITING;
        const tokens = String(attempt.text ?? "")
          .split(/[^\p{L}]+/u)
          .filter((t) => t.length > 0);
        const words = tokens.map((token) => ({
          token,
          status: fixture.scriptOk(token)
            ? fixture.known.has(token)
              ? ("known" as const)
              : ("unknown" as const)
            : ("invalid-script" as const),
        }));
        const usedTargets = (attempt.targets ?? []).filter((id) => {
          const forms = fixture.forms[id];
          return forms ? tokens.some((t) => forms.includes(t)) : false;
        });
        const known = [...new Set(tokens.filter((t) => fixture.known.has(t)))];
        const at = new Date().toISOString().slice(0, 19) + "Z";
        const rows = this.writingJournal.get(attempt.profile_id) ?? [];
        rows.unshift({
          id: `wj-fake-${this.nextWritingJournal++}`,
          pack_id: attempt.pack_id,
          text: attempt.text,
          word_count: tokens.length,
          targets_used: usedTargets.length,
          occurred_at: at,
        });
        const uniq = this.writingKnown.get(attempt.profile_id) ?? new Set<string>();
        for (const token of known) uniq.add(token);
        this.writingKnown.set(attempt.profile_id, uniq);
        this.writingJournal.set(attempt.profile_id, rows);
        return {
          words,
          used_targets: usedTargets,
          word_count: tokens.length,
          dictionary_word_count: known.length,
        };
      }
      case "writing_journal": {
        return this.writingJournal.get(String(args.profileId)) ?? [];
      }
      case "writing_meters": {
        const rows = this.writingJournal.get(String(args.profileId)) ?? [];
        const weekAgo = Date.now() - 7 * 86_400_000;
        return {
          attempts_this_week: rows.filter((r) => Date.parse(r.occurred_at) >= weekAgo).length,
          unique_dictionary_words: this.writingKnown.get(String(args.profileId))?.size ?? 0,
        };
      }
      case "free_speaking_check": {
        // SPEAK-PRACTICE-001: mirrors lib.rs `free_speaking_check_at`. The
        // RU fixture machine has no aligner sidecar (same posture as
        // dictation_check above); with the model preference off the check
        // abstains before any audio is looked at; on the JA fixture with a
        // model the recognizer hears every prompt word.
        const attempt = (args.attempt ?? {}) as Record<string, unknown>;
        const target = String(attempt.target_text ?? "");
        const abstain = (reason: string) => ({
          words: [],
          heard: "",
          target,
          score: null,
          abstain_reason: reason,
          mode: "guided" as const,
        });
        if (String(attempt.pack_id ?? "") === RU) return abstain("aligner-unavailable");
        if (this.speechModel === "off") return abstain("speech-model-off");
        const words = target
          .split(/\s+/)
          .filter((w) => w.length > 0)
          .map((surface) => ({ surface, status: "matched" as const }));
        return {
          words,
          heard: target,
          target,
          score: 1,
          abstain_reason: null,
          mode: "guided" as const,
        };
      }
      case "dictation_check": {
        const attempt = (args.attempt ?? {}) as Record<string, unknown>;
        const target = String(attempt.target_text ?? "");
        // RU-MODALITY-PRACTICE-001: mirrors `dictation_check_at` for the
        // shipped pack — the ASR language now comes from the pack manifest
        // (`pack_asr_language`, lib.rs), and this manifest's `target_locale:
        // ru-RU` resolves to "ru", so the check proceeds to the aligner
        // probe. This machine has no speech aligner, so it abstains BEFORE
        // any model runs. Russian audio never receives a `matched: false`
        // verdict (ADR-0017 forbids manufacturing one).
        if (String(attempt.pack_id ?? "") === RU) {
          return {
            matched: null,
            heard: "",
            target,
            abstain_reason: "aligner-unavailable",
            mode: "guided",
          } satisfies DictationResult;
        }
        // Grounded in lib.rs `aligner_probe` + `dictation_check_at`: with the
        // model preference off the check abstains and never answers a verdict.
        if (this.speechModel === "off") {
          const result: DictationResult = {
            matched: null,
            heard: "",
            target,
            abstain_reason: "speech-model-off",
            mode: "guided",
          };
          return result;
        }
        return {
          matched: true,
          heard: target,
          target,
          abstain_reason: null,
          mode: "guided",
        } satisfies DictationResult;
      }
      case "listening_audio": {
        // The RU fixture answers exactly as lib.rs `listening_audio_at`
        // answers for a pack whose media manifest declares the asset: the
        // shipped pack's media/manifest.jsonl has 4856 rows, including one
        // for each of `ru.sent.b2.j1`..`j4` — every one `provenance:
        // model-output`, synthesizer `qwen3-tts` — so the answer is playable
        // bytes labelled with that provenance. A checkout without the
        // generated `.wav` bytes (they are gitignored) takes the engine's
        // miss path instead, which other tests already exercise.
        const pack = this.activePack(this.profile(args.profileId));
        if (pack.id === RU && RU_SENTENCES.some((s) => s.id === String(args.contentId))) {
          return { wav_b64: RU_MEDIA_WAV_B64, source: "model-output" };
        }
        // A fixture pack that ships no media keeps the honest answer: the
        // engine's own miss (lib.rs `MEDIA_MISSING_CODE`). It is thrown as
        // the bare string Tauri rejects command errors with, so the app's
        // K-78 idiom parses the token and quotes the engine's sentence.
        throw "media-asset-missing: This pack does not ship audio for this item, and the app never synthesizes speech, so there is nothing to play.";
      }
      case "profile_export": {
        const p = this.profile(args.profileId);
        const bundle = {
          format_version: 2,
          exported_at: "2026-10-14T09:00:00Z",
          profile: { id: p.id, display_name: p.display_name },
          settings: [
            { key: "microphone-enabled", value: p.micEnabled },
            { key: "romaji-mode", value: p.romaji },
            { key: "study-budget", value: p.budget },
            { key: "kana-keyboard", value: p.kana },
          ],
          goals: Array.from({ length: p.goals }, (_, i) => `${p.id}.goal.${i}`),
          pack_installations: p.installs.map((id) => ({
            pack_id: id,
            version: PACKS[id]?.version ?? "0.0.0",
          })),
          selected_packs: p.active ? [[p.active, PACKS[p.active]?.version ?? "0.0.0"]] : [],
          content_versions: [],
          evidence: Array.from({ length: p.events }, (_, i) => ({ id: `ev-${i}` })),
          corrections: [],
          mastery_snapshots: [],
          scheduler_state: p.schedule.map((s) => ({ ...s })),
          mined_items: Array.from({ length: p.savedWords }, (_, i) => ({ id: `mine-${i}` })),
        };
        const path = `/home/learner/.local/share/openlang/exports/${p.id}-20261014T090000Z.json`;
        this.files.set(path, JSON.stringify(bundle));
        return path;
      }
      case "profile_import_preview": {
        const bundle = this.readBundle(String(args.path));
        return {
          format_version: bundle.format_version,
          supported: bundle.format_version >= 1 && bundle.format_version <= 2,
          source_profile_name: String(bundle.profile.display_name),
          exported_at: String(bundle.exported_at),
          events: bundle.evidence.length,
          corrections: bundle.corrections.length,
          goals: bundle.goals.length,
          mastery: bundle.mastery_snapshots.length,
          saved_words: bundle.mined_items.length,
          scheduled_items: bundle.scheduler_state.length,
          pack_installs: bundle.pack_installations.length,
          selected_packs: bundle.selected_packs.length,
          recordings: 0,
          warnings: [],
        } satisfies ImportPreview;
      }
      case "profile_import": {
        if (String(args.mode) !== "new") {
          throw new Error("this build restores a backup as a new profile");
        }
        const bundle = this.readBundle(String(args.path));
        const id = `profile-${this.nextProfile++}`;
        const settings = new Map(
          (bundle.settings as { key: string; value: unknown }[]).map((s) => [s.key, s.value]),
        );
        const selected = (bundle.selected_packs as [string, string][])[0]?.[0] ?? null;
        if (selected && !this.installed.has(selected)) this.install(selected);
        this.profiles.set(id, {
          id,
          display_name: String(bundle.profile.display_name),
          active: selected,
          installs: (bundle.pack_installations as { pack_id: string }[]).map((i) => i.pack_id),
          schedule: (bundle.scheduler_state as Scheduled[]).map((s) => ({ ...s })),
          budget: Number(settings.get("study-budget") ?? 5),
          micEnabled: Boolean(settings.get("microphone-enabled")),
          romaji: String(settings.get("romaji-mode") ?? "auto") as RomajiMode,
          kana: String(settings.get("kana-keyboard") ?? "off") as KanaKeyboardMode,
          events: (bundle.evidence as unknown[]).length,
          goals: (bundle.goals as unknown[]).length,
          savedWords: (bundle.mined_items as unknown[]).length,
          unitsDone: new Set(),
          capstoneWorld: false,
          capstoneAttempts: new Map(),
          gradedGroups: new Set(),
          correctContent: new Set(),
        });
        const p = this.profiles.get(id)!;
        return {
          profile_id: p.id,
          display_name: p.display_name,
          events: p.events,
          goals: p.goals,
          saved_words: p.savedWords,
          scheduled_items: p.schedule.length,
          warnings: [],
        } satisfies ImportOutcome;
      }
      case "plugin:event|listen": {
        const eventId = this.nextListener++;
        this.listeners.set(eventId, Number(args.handler));
        return eventId;
      }
      case "plugin:event|unlisten": {
        const handler = this.listeners.get(Number(args.eventId));
        if (handler !== undefined) {
          this.listeners.delete(Number(args.eventId));
          this.callbacks.delete(handler);
        }
        return null;
      }
      default:
        throw new Error(`unimplemented command: ${cmd}`);
    }
  }

  private demofail(): never {
    throw new Error("this pack declares no pronunciation contrasts");
  }

  private readBundle(path: string): {
    format_version: number;
    exported_at: string;
    profile: { id: string; display_name: string };
    settings: { key: string; value: unknown }[];
    goals: unknown[];
    pack_installations: { pack_id: string }[];
    selected_packs: [string, string][];
    evidence: unknown[];
    corrections: unknown[];
    mastery_snapshots: unknown[];
    scheduler_state: Scheduled[];
    mined_items: unknown[];
  } {
    const json = this.files.get(path);
    if (!json) throw new Error(`backup not found: ${path}`);
    return JSON.parse(json);
  }

  /** The Tauri event plugin's own registry, which `listen`'s cleanup needs. */
  unregisterListener(_event: string, eventId: number): void {
    const handler = this.listeners.get(eventId);
    if (handler !== undefined) {
      this.listeners.delete(eventId);
      this.callbacks.delete(handler);
    }
  }
}

export type Mounted = {
  engine: LearnerEngine;
  /** Flush the fake IPC promises and the React commits they trigger. */
  settle(rounds?: number): Promise<void>;
  /** Text a learner would read at `selector` ("" when nothing is there). */
  text(selector: string): string;
  section(label: string): HTMLElement;
  button(scope: string | HTMLElement, label: string): HTMLButtonElement;
  click(target: Element): Promise<void>;
  type(input: HTMLInputElement | HTMLTextAreaElement, value: string): Promise<void>;
  unmount(): Promise<void>;
};

/** Mount the shipped <App/> exactly as main.tsx does, behind the fake shell. */
export async function mountApp(engine: LearnerEngine): Promise<Mounted> {
  const w = window as unknown as Record<string, unknown>;
  w.__TAURI_INTERNALS__ = {
    invoke: (cmd: string, args?: Record<string, unknown>) => engine.run(cmd, args ?? {}),
    transformCallback: (callback: (value: unknown) => void, once?: boolean) =>
      engine.addCallback(callback, once),
  };
  w.__TAURI_EVENT_PLUGIN_INTERNALS__ = {
    unregisterListener: (event: string, eventId: number) =>
      engine.unregisterListener(event, eventId),
  };

  const host = document.createElement("div");
  host.id = "root";
  document.body.append(host);
  let root: Root | undefined;
  await act(async () => {
    root = createRoot(host);
    root.render(<App />);
  });

  const settle = async (rounds = 8) => {
    for (let i = 0; i < rounds; i++) {
      await act(async () => {
        await new Promise((resolve) => setTimeout(resolve, 0));
      });
    }
  };

  const mounted: Mounted = {
    engine,
    settle,
    text: (selector) => (document.querySelector(selector)?.textContent ?? "").replace(/\s+/g, " "),
    section: (label) => {
      const el = document.querySelector(`[aria-label="${label}"]`);
      if (!el) throw new Error(`no section named "${label}" is on screen`);
      return el as HTMLElement;
    },
    button: (scope, label) => {
      const root = typeof scope === "string" ? mounted.section(scope) : scope;
      const buttons = [...root.querySelectorAll("button")];
      // The accessible name counts as part of the label: a chooser card's
      // Continue button is addressed by the learner-visible profile name.
      const labels = buttons.map((b) =>
        `${(b.textContent ?? "").trim()} ${(b.getAttribute("aria-label") ?? "").trim()}`.trim(),
      );
      // An exact label wins; failing that, the first control whose text
      // carries it — a plan row leads with its reason ("New material"), and
      // the word the learner will practise comes after it.
      let at = labels.indexOf(label);
      if (at === -1) at = labels.findIndex((t) => t.includes(label));
      const found = at === -1 ? undefined : buttons[at];
      if (!found) {
        throw new Error(
          `no button carrying "${label}" in "${root.getAttribute("aria-label") ?? "?"}` +
            `" (saw: ${labels.join(" | ")})`,
        );
      }
      return found as HTMLButtonElement;
    },
    click: async (target) => {
      await act(async () => {
        (target as HTMLElement).click();
      });
      await settle(2);
    },
    type: async (input, value) => {
      // Accept inputs and textareas alike: the native `value` setter lives on
      // each element's own prototype, so pick it by constructor (calling the
      // input setter on a textarea is an illegal invocation).
      const proto =
        input instanceof window.HTMLTextAreaElement
          ? window.HTMLTextAreaElement.prototype
          : window.HTMLInputElement.prototype;
      const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
      await act(async () => {
        setter?.call(input, value);
        input.dispatchEvent(new window.Event("input", { bubbles: true }));
      });
      await settle(2);
    },
    unmount: async () => {
      await act(async () => {
        root?.unmount();
      });
      delete w.__TAURI_INTERNALS__;
      delete w.__TAURI_EVENT_PLUGIN_INTERNALS__;
      host.remove();
    },
  };
  await settle();
  return mounted;
}

/** Install the browser seams the mic-capture path needs: a granted
 * microphone and a Web Audio graph that hands the app real frames.
 * happy-dom ships neither, and the app's capture code is the real thing. */
export function grantMicrophone(): void {
  const stream = {
    getTracks: () => [{ stop: () => undefined }],
  } as unknown as MediaStream;
  Object.defineProperty(window.navigator, "mediaDevices", {
    configurable: true,
    value: {
      getUserMedia: async () => stream,
      enumerateDevices: async () => [
        { kind: "audioinput", deviceId: "mic-default", label: "Test microphone" },
      ],
    },
  });

  class FakeScriptProcessor {
    onaudioprocess:
      ((e: { inputBuffer: { getChannelData: (n: number) => Float32Array } }) => void) | null = null;
    connect(): void {
      // One real frame, delivered after the app has attached its handler.
      setTimeout(() => {
        const data = new Float32Array(4096);
        for (let i = 0; i < data.length; i++) data[i] = Math.sin(i / 24) * 0.2;
        this.onaudioprocess?.({ inputBuffer: { getChannelData: () => data } });
      }, 0);
    }
    disconnect(): void {
      this.onaudioprocess = null;
    }
  }

  class FakeAudioContext {
    readonly sampleRate = 48000;
    readonly destination = {};
    createMediaStreamSource() {
      return { connect: () => undefined, disconnect: () => undefined };
    }
    createScriptProcessor() {
      return new FakeScriptProcessor();
    }
    async close(): Promise<void> {
      /* nothing to release */
    }
  }

  Object.defineProperty(globalThis, "AudioContext", {
    configurable: true,
    value: FakeAudioContext,
  });
}

/** Count the playbacks the app actually starts: wraps the media element's
 * own `play()`, which happy-dom runs for real (it resolves and dispatches
 * `play`/`playing`). A Play button that never reaches `play()` is a dead
 * button, and this count says so — the alternative is a learner pressing it
 * on a broken card and no test noticing. */
export function trackAudioPlayback(): () => number {
  let plays = 0;
  const proto = window.HTMLMediaElement.prototype;
  const realPlay = proto.play;
  proto.play = async function play(this: HTMLMediaElement): Promise<void> {
    plays += 1;
    return realPlay.call(this);
  };
  return () => plays;
}

/**
 * Decode the base64 WAV a dictation attempt carries and report what it
 * actually is, so a journey that claims "the shipped capture path recorded"
 * can prove it (sweep finding 23, 2026-10-26: two journeys pinned the clip
 * as merely "a non-empty string", contradicting their own headers). The
 * decode uses the same web APIs the app has — `atob`/`DataView`, never
 * node's `Buffer` — and throws when the bytes are not a RIFF/WAVE file at
 * all. `frames` counts whole 4096-sample capture frames after the 44-byte
 * header, the exact shape the capture seam emits.
 */
export function wavFacts(wavB64: unknown): { sampleRate: number; frames: number } {
  if (typeof wavB64 !== "string" || wavB64.length === 0) {
    throw new Error("the attempt carried no base64 WAV payload");
  }
  const raw = atob(wavB64);
  const wav = Uint8Array.from(raw, (c) => c.charCodeAt(0));
  const view = new DataView(wav.buffer);
  const tag = (at: number) => String.fromCharCode(...Array.from(wav.subarray(at, at + 4)));
  if (tag(0) !== "RIFF" || tag(8) !== "WAVE") {
    throw new Error("the attempt payload is not a RIFF/WAVE file");
  }
  const sampleRate = view.getUint32(24, true);
  const bits = view.getUint16(34, true);
  const channels = view.getUint16(22, true);
  if (sampleRate !== 48000 || bits !== 16 || channels !== 1) {
    throw new Error(
      `the WAV is not the capture format: ${sampleRate} Hz, ${bits} bit, ${channels} ch`,
    );
  }
  const bytes = wav.length - 44;
  if (bytes < 4096 * 2 || bytes % (4096 * 2) !== 0) {
    throw new Error(`the WAV holds ${bytes} bytes — not whole 4096-sample frames`);
  }
  return { sampleRate, frames: bytes / (4096 * 2) };
}

/**
 * TODAY-SLIM-001 retired the per-activity plan rows: the frontier pill is the
 * one start affordance and the session carries the learner through the plan in
 * order, so the journeys walk the session's own legs. This is one leg: click the
 * session's continue control, read the bridge that names the next runner verb,
 * wait the transition out, and hand back the runner section the bridge opened.
 * The bridge assertions are the contract — a session that advances silently,
 * re-renders the lesson card, or bridges to a verb the runner never declared
 * fails here instead of on the next click. (FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001:
 * this helper sat byte-identically in two RU journeys.)
 */
export async function continueSession(app: Mounted, nextVerb: string): Promise<HTMLElement> {
  await app.click(app.button(app.section("Practice"), "Continue to next activity"));
  await app.settle();
  const bridge = document.querySelector('[data-testid="session-bridge"]');
  if (!bridge) throw new Error("the session advanced without showing a bridge");
  expect(bridge.textContent).toContain(`Next: ${nextVerb}`);
  // The bridge is a transition, not a gate: the runner opens on its own.
  await new Promise((r) => setTimeout(r, 1500));
  await app.settle();
  expect(document.querySelector('[data-testid="session-bridge"]')).toBeNull();
  expect(document.querySelector('[aria-label="Lesson"]')).toBeNull();
  return app.section("Practice");
}

/**
 * The guided-speaking card's own proof that speaking stays formative (ADR-0017):
 * the spoken check answers with the engine's abstention and names the missing
 * capability — this machine has no speech aligner — while the card shows no
 * match verdict and no score, and still says out loud that the practice is not
 * graded. A card that graded the take trips the notice text, the absent
 * `.verdict`, or the formative footnote. (FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001:
 * hoisted from the two RU journeys that carried this block byte-identically.)
 */
export function expectSpeakingAbstention(speaking: HTMLElement): void {
  // The card answers with the abstention, naming the missing capability —
  // this machine has no speech aligner — and never a match verdict.
  const notice = speaking.querySelector('[data-testid="speak-check"]');
  if (!notice) throw new Error("the guided card rendered no spoken-check notice");
  expect(notice.textContent).toContain("abstained");
  expect(notice.textContent).toContain("aligner-unavailable");
  expect(notice.textContent).not.toMatch(/matched|not quite|correct|wrong/i);
  expect(speaking.querySelector(".verdict")).toBeNull();
  expect(speaking.textContent).toContain(
    "Speaking practice is formative: it is not scored, and it never counts toward mastery.",
  );
}

/**
 * The guided-speaking card the session opens for a speak row (ADR-0017): it
 * shows the plan's declared sentence with the pack's own reference audio and
 * is deliberately ungradeable — no choices, no `Check` control, no verdict,
 * no live status, and no score pattern anywhere on the card. The sentence is
 * the only value this card pins that is journey-specific, so it arrives from
 * the call site and nothing else is parametrized. (ARCH-HOTSPOT-2026-12-20:
 * hoisted verbatim from the two RU journeys that carried this block
 * byte-identically, sentence identifier aside.)
 */
export function expectGuidedSpeakingCard(
  app: Mounted,
  speaking: HTMLElement,
  sentence: string,
): void {
  // The declared sentence, with the pack's own reference audio offered —
  // and no submit, no verdict, no score.
  expect(speaking.querySelector("h2")?.textContent).toBe("Say the sentence aloud");
  expect(speaking.textContent).toContain(sentence);
  expect(app.button(speaking, "Play the sentence")).toBeTruthy();
  expect(speaking.querySelector('[aria-label="Choices"]')).toBeNull();
  const labels = [...speaking.querySelectorAll("button")].map((b) => (b.textContent ?? "").trim());
  expect(labels).not.toContain("Check");
  expect(speaking.querySelector(".verdict")).toBeNull();
  expect((speaking.querySelector('[aria-live="polite"]')?.textContent ?? "").trim()).toBe("");
  expect(speaking.textContent).not.toContain("Correct");
  expect(speaking.textContent).not.toMatch(/\d+\s*\/\s*\d+|\d+\s*%/);
}

/**
 * The speaking stage's recording proof: the learner speaks for real, and the
 * shipped capture path sends the clip to `dictation_check` with the card's own
 * surface as the target and the installed pack as its pack; sweep finding 23
 * (2026-10-26) demands the payload decode as that recording — a real 48 kHz
 * mono WAV of whole capture frames, not just a non-empty string. The target
 * sentence arrives from the call site; the pack pin (RU) is shared by both
 * journeys as measured. (ARCH-HOTSPOT-2026-12-20: hoisted verbatim from the
 * two RU journeys that carried this block identically apart from one prose
 * comment, which keeps ru-modality's fuller wording.)
 */
export async function expectRecordedDictationCheck(
  app: Mounted,
  engine: LearnerEngine,
  speaking: HTMLElement,
  sentence: string,
): Promise<void> {
  // Speak along for real: the shipped capture path records, and the clip
  // goes to dictation_check with the card's own surface as the target.
  await app.click(app.button(speaking, "Record yourself"));
  await app.settle();
  await app.click(app.button(speaking, "Stop"));

  const check = engine.lastArgsFor("dictation_check");
  const attempt = (check?.attempt ?? {}) as Record<string, unknown>;
  expect(attempt.pack_id).toBe(RU);
  expect(attempt.target_text).toBe(sentence);
  // Sweep finding 23 (2026-10-26): this header claims the shipped
  // capture path recorded, so the payload must decode as that
  // recording — a real 48 kHz mono WAV of whole capture frames, not
  // just a non-empty string.
  expect(wavFacts(attempt.wav_b64)).toEqual({ sampleRate: 48000, frames: 1 });
}
