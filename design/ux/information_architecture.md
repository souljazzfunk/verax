# Information Architecture — UX-IA v0.1

Owner: 06 UX Designer · Status: proposal (awaiting Technical Lead / Game Designer review) · Date: 2026-12-15 JST

## 1. Design goals

1. **Portopia / Okhotsk feel, web-native handling.** Keep the classic three-part screen (scene picture, command list, message window) but remove the friction of the 1980s: no verb guessing, no pixel hunting, no retyping.
2. **The player is the one being hunted.** Unlike a detective game, the main pressure is *exposure*. The UI must always show three things at a glance: where I am, what time it is there, and how close the pursuers are.
3. **Facts vs. guesses.** The notebook separates confirmed facts (written by the engine via `note` actions) from the player's own hypotheses (player-written). Unverified things are never shown as confirmed.
4. **No accidental spoilers.** Verb and target lists only show what the engine says is available now. Hidden targets do not appear as greyed-out entries, because a greyed entry tells the player something exists.
5. **Bilingual, switchable any time.** JA/EN toggle in the HUD, applied instantly, including notebook and saves. Sans-serif only.
6. **Resume after days.** On load the player sees a "story so far" recap built from notebook facts plus the current objective.

## 2. Screen inventory

| ID | Screen | Purpose | Entry |
|---|---|---|---|
| S01 | Title | New game, Continue, Load, Language, Settings | App start |
| S02 | Chapter card | Chapter title, place, local date/time | `goto` into a new chapter |
| S03 | Main play | Scene, HUD, commands, messages | Default |
| S04 | Notebook drawer | Facts / Items / People / Timeline / Map / My theories | `N`, HUD button |
| S05 | Terminal panel | OPSEC decisions on a computer (encrypt, which network, which tool) | `choice` with `ui: "terminal"` |
| S06 | Phone / call panel | Calls and encrypted chat with contacts | `choice` with `ui: "phone"` (optional) |
| S07 | Choice dialog | Ordinary branch menu | `choice` |
| S08 | Capture | Failure: cause, what gave you away, Retry | heat = max or capture ending |
| S09 | Ending | Result, epilogue, real-history note, stats | `ending` |
| S10 | Save / Load | Autosave + 3 slots | Menu |
| S11 | Settings | Text speed, font size, reduce motion, sound, high contrast | Menu |
| S12 | Recap | "Story so far" on Continue | Continue / Load |

## 3. Structure

```mermaid
flowchart TD
  T[S01 Title] -->|New| C[S02 Chapter card]
  T -->|Continue / Load| R[S12 Recap]
  R --> M
  C --> M[S03 Main play]
  M <--> N[S04 Notebook]
  M --> K[S05 Terminal]
  M --> P[S06 Phone]
  M --> CH[S07 Choice]
  K --> M
  P --> M
  CH --> M
  M -->|heat max / capture| X[S08 Capture]
  X -->|Retry from checkpoint| M
  M -->|ending| E[S09 Ending]
  M <--> SV[S10 Save/Load]
  M <--> ST[S11 Settings]
  E --> T
```

## 4. Main play regions (S03)

| Region | Content | Data source (engine) |
|---|---|---|
| HUD | Location name, local clock + TZ abbreviation (HST / HKT / MSK), date, Heat meter, Notebook, Menu, JA/EN | `scene.location`, `scene.tz`, game clock, `heat`, `heatMax` |
| Scene viewport | Background art, optional character portrait, subtle state effects (heat vignette) | `scene.image`, speaker portrait |
| Message window | Speaker name + text, typewriter (skippable), history (log) | `say` actions |
| Command panel | Verbs (step 1) → targets (step 2) → result | `scene.commands[]` filtered by conditions |
| Toasts | "Notebook updated", "Item received", "Time +30 min", "Heat +1" | `note`, `give`, `time`, `heat` actions |

## 5. Notebook (S04) tabs

| Tab | Shows | Rule |
|---|---|---|
| Facts | Facts added by `note` actions, grouped by chapter | Always "confirmed" style (solid marker) |
| My theories | Free text the player writes; can link facts | Dashed style, never mixed with facts |
| Items | Inventory and evidence with picture + description; "Show" / "Use" shortcuts | From `give`/`take` |
| People | Met characters, one-line role, last known place | From characters met (flag or first `say`) |
| Timeline | Auto log: local time + place + key event | From `time` + `goto` + `note` |
| Map | World map with route travelled; tap a place to see its facts | From visited scenes |
| Log | Full message history | From `say` |

## 6. Heat (pursuit) presentation

- 5-segment bar labelled **追跡度 / HEAT**. Segment count = `heatMax` (default 5).
- Each change shows a toast with the *reason* ("Used hotel Wi-Fi without VPN"), so failure teaches. The engine needs a `reason` string on `heat` actions (requested from Technical Lead).
- At heat ≥ max−1: red vignette, a soft pulse, and the music cue `tension_high` (Sound Director). With reduce-motion on, no pulse; the bar turns solid red with the word "CRITICAL / 危険".
- Heat is never the only signal: colour + text + icon (accessibility).

## 7. Language

- Toggle in HUD, key `L`. All `{ja, en}` strings swap immediately; current message re-renders in the new language without replaying the typewriter.
- Proper nouns follow a glossary (`canon/glossary`, owned by Scenario Writer). UI strings live in `src/i18n/ui.json` (owned by Technical Lead; keys listed in `component_specifications.md`).
- Default language from `navigator.language` (ja → JA, else EN); saved in localStorage.

## 8. Accessibility & platforms

- Keyboard: every action reachable. Touch: 44×44 px minimum targets, primary actions in the bottom 40% of a phone screen.
- Contrast ≥ 4.5:1 for body text in both themes.
- Font size setting: S / M / L (16 / 18 / 21 px base).
- Sound off is fully playable; no information is audio-only.
- Reduce motion respects `prefers-reduced-motion`.

## Report

- **Deliverables:** this file, `user_flows.md`, `component_specifications.md`, `design_tokens.json`, `wireframes/`, `interactive_prototype/index.html`.
- **Decisions:** three-part classic layout; heat meter with reasons; facts/theories split; hidden targets never greyed out.
- **Assumptions:** engine data format as described by Technical Lead (verbs → targets → actions, `{ja,en}` strings, `heat`, `time`, `note`, `choice`, `checkpoint`, `ending`).
- **Dependencies:** Technical Lead (DOM/i18n), Art Director (palette harmonised with tokens, image ratio 16:9), Sound Director (cue names), Game Designer (heat rules, verbs list).
- **Risks:** free-text input (project spec) is not in the current engine; UI slot reserved but hidden until the LLM layer exists.
- **Open issues:** `heat` reason field; `choice.ui` hint; whether chapters carry a title card.
- **Acceptance criteria:** a first-time player on a phone can pick any command with one thumb, and can say location, local time and danger level within 2 s of looking at the screen.
