---
id: TECH-DATA-FORMAT
version: 0.5.0
owner: 09 Technical Lead
updated: 2026-12-16 (JST)
---

# Scenario data format

One JSON file drives the whole game. The engine (`src/js/engine.js`) holds no story text.
Validate any scenario with `node tools/validate.mjs path/to/scenario.json`. It checks
bilingual text, every reference, and searches every reachable state for endings and soft-locks.

```mermaid
flowchart LR
  A[scenario.json] --> B[validate.mjs<br/>lint + state search]
  A --> C[Engine<br/>state, actions, conditions]
  C -->|events| D[UI main.js]
  D -->|act / choose / cancel| C
  D --> E[art.js → SceneFX]
  D --> F[sound.js → Sound engine]
  C --> G[(save slots / save codes)]
```

## Rules

- Every player-facing string is a pair: `{ "ja": "…", "en": "…" }`. A missing side fails validation.
- Times are UTC ISO strings. Each scene names an IANA zone (`Asia/Hong_Kong`, `Europe/Moscow`, `Pacific/Honolulu`). The HUD shows local time and JST (D-007, D-009).
- The engine changes state only through the actions below. A future LLM layer may choose among available commands; it never adds actions.

## Top level

| Key | Type | Notes |
|---|---|---|
| `meta` | object | `id`, `version`, `title`, `subtitle`, `kicker`, `start` (scene id), `startTime` (UTC), `startItems`, `heat` `{initial, max, captureEnding}`, `defaultResponse`, `placeholder`, `titleMusic`, `titleImage` |
| `flags` | object | Initial flag values |
| `counters` | object | Hidden numbers, e.g. `"trace": {"initial":0,"min":0,"max":100,"track":true}`. `track` logs changes in the cause log. Never shown in the UI. |
| `characters` | object | `id → { name }`, used by `speaker` |
| `items` | object | `id → { name, desc, aliases:{ja:[],en:[]} }` |
| `verbs` | object | Optional custom verbs `id → {ja,en}`. Built in: move, look, talk, ask, show, take, use, call, think |
| `scenes` | object | See below |
| `triggers` | array | `{ id, if, actions, scenes?, once? }`, checked after every action; once by default |
| `endings` | object | `id → { type, title, text, by? }`, type is `captured` · `failed` · `escaped` · `neutral` |

## Scene

```json
"hotel_room": {
  "location": {"ja":"…","en":"…"}, "sublocation": {"ja":"…","en":"…"},
  "tz": "Asia/Hong_Kong",
  "art": "hk_mira_1014",          // assets/art/scenes/<id>/scene.json (SceneFX)
  "image": "path.svg",            // fallback when no art
  "palette": ["#2b3c52","#080c12"],// fallback gradient
  "weather": "rain",              // optional override; Art's scene.json fx is the default
  "clockAt": "2013-06-03T13:00:00Z", // on entry: clock = max(clock, clockAt)
  "clockMode": "set",              // optional: clock = clockAt exactly (flashbacks)
  "music": "hk_hotel", "ambience": "hotel_room",
  "checkpoint": true,             // snapshot on entry; capture retries from here
  "onEnter": [actions], "onReturn": [actions],
  "commands": [
    { "verb": "look", "if": cond, "targets": [
      { "id": "door", "label": {…}, "aliases": {"ja":[…],"en":[…]}, "if": cond, "once": true, "actions": [actions] }
    ]},
    { "verb": "show", "fromItems": true, "targets": [...], "fallback": [actions] }
  ]
}
```

A verb with one target runs at once. `fromItems` lists the inventory as targets. A command that
matches nothing prints `meta.defaultResponse` and costs no time.

## Actions

Each action is an object; keys in one object run in this order: say, set, inc, heatFrom, give, take,
note, heat, time, sfx, sting, bgm, checkpoint, if, choice, ending, goto.

| Action | Example | Effect |
|---|---|---|
| say | `{"say":{…},"speaker":"lawyer"}` | Show a line; the player advances |
| set | `{"set":{"secure":true}}` | Set flags |
| inc | `{"inc":{"trace":5}}` | Add to a flag or counter (clamped) |
| heatFrom | `{"heatFrom":{"counter":"trace","factor":0.5,"reset":false}}` | Audit: heat += counter × factor |
| give / take | `{"give":"usb_os"}` | Inventory |
| note | `{"note":{"id":"n1","text":{…},"kind":"fact","confidence":"confirmed"}}` | Notebook fact. `confidence`: confirmed · claim · rumor; `kind:"guess"` for hunches |
| heat | `{"heat":35,"reason":{…}}` | Change heat. `reason` (alias `cause`) shows in the toast and capture screen; defaults to the command or choice label |
| time | `{"time":12}` | Advance the clock in **minutes** (1440 = a day). Lint warns above 2 days; the engine records a warning when a scene is entered a day or more after its `clockAt` |
| sfx / sting / bgm | `{"sfx":"knock"}` | Sound ids from design/sound/music_cue_sheet.yaml |
| clockTo | `{"clockTo":"2013-06-03T10:00:00+08:00"}` | Move the clock to a moment the text names (forward only) |
| checkpoint | `{"checkpoint":true}` | Snapshot now |
| if | `{"if":cond,"then":[…],"else":[…]}` | Branch |
| choice | `{"prompt":{…},"ui":"terminal","status":[{"label":"TOR","if":"tor_on"}],"cancel":true,"choice":[{"label":{…},"detail":{…},"if":cond,"actions":[…]}]}` | Menu. `ui:"terminal"` opens the full-screen terminal; `status` lights its top line; `cancel` allows Esc |
| ending | `{"ending":"caught_door"}` | End the game |
| goto | `{"goto":"hotel_lobby"}` | Enter a scene; the rest of the list is skipped |

A choice pauses everything after it, including actions in enclosing lists and the trigger that
opened it. They run after the player picks, unless the pick moved the player or ended the game.

## Conditions

| Form | Meaning |
|---|---|
| `"flag"` / `"!flag"` | Flag truthy / falsy |
| `{"flag":"trace","gte":60}` | Compare (`eq ne gt gte lt lte`) |
| `{"has":"item"}` · `{"visited":"scene"}` · `{"scene":"id"}` | Inventory, history, location |
| `{"heat":{"gte":50}}` · `{"time":{"gte":"2013-06-09T00:00:00Z"}}` | Heat, clock |
| `{"all":[…]}` · `{"any":[…]}` · `{"not":…}` · `[…]` | Logic (array = all) |

## Capture and retry

Heat at `meta.heat.max` fires `captureEnding`. Any ending of type `captured` or `failed` offers
"Retry from checkpoint". Retry restores the snapshot and replays the scene. Notebook facts and the
player's own theories survive the retry. The capture screen lists the three largest heat causes in
the order they happened (`engine.topCauses()`); `state.causes` holds the full log.

## Saves

Autosave after every command and checkpoint, three manual slots, and portable save codes
(`SE1.` + base64 JSON) for moving between devices. All in `localStorage`.

## Commands for developers

```
npm i              # esbuild, for the single-file build only
npm test           # engine, parser, i18n, scenario reachability
npm run validate   # lint + state search of src/data/scenario.json
npm run build      # dist/index.html, everything inlined (art, sound, scenario)
npm run serve      # then open http://localhost:8765/src/index.html
```

URL options: `?lang=en`, `?scenario=path/to/other.json`.

## meta.missionBoard (R2, 2026-12-16)
Hawaii task board. The engine draws it; the scenario never hard-codes it.
```json
{"if": <cond: board shown while true>,
 "tasks": [{"id": "MB7", "label": {"ja","en"}, "done": <cond>, "available": <cond|null>,
            "note": {"flag": "inf_i_carry_before_leave", "after": ["MB5"], "before": [], "text": {"ja","en"}}}]}
```
- Status: `done` if `done` holds, else `open` if `available` holds (null = always), else `locked`.
- `note` is shown only once `note.flag` is set (the player solved that deduction); before then the row reads "not worked out yet". The order is never shown otherwise.
- UI: a Board button in the HUD and a first tab in the notebook (key B). It opens by itself once, the first time it appears.
- Source: narrative/tools/mission_board.py (imported by build_scenario.py). Engine helper: `boardView(scenario, state)`.
