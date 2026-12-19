# Component Specifications — UX-COMP v0.1

Owner: 06 UX Designer · Date: 2026-12-15 JST · Class prefix `se-`, tokens in `design_tokens.json` (`--se-*`). Reference build: `interactive_prototype/index.html`.

## Layout

```
Desktop ≥ 900px                                Mobile < 900px
┌──────────────────────────────┬────────────┐   ┌──────────────────────┐
│ se-hud (overlay on scene)    │            │   │ se-hud (sticky)      │
│ ┌──────────────────────────┐ │ se-commands│   ├──────────────────────┤
│ │ se-scene 16:9           │ │  verbs     │   │ se-scene 16:9       │
│ │                          │ │  ──────    │   ├──────────────────────┤
│ └──────────────────────────┘ │  targets   │   │ se-msg (flex grow)   │
├──────────────────────────────┤            │   │                      │
│ se-msg                       │            │   ├──────────────────────┤
└──────────────────────────────┴────────────┘   │ se-commands 3×3 grid │
                                                │ (bottom, thumb zone) │
                                                └──────────────────────┘
```

Max width `--se-maxw` (1280px), centred. Landscape phones (height < 500px) use the desktop layout with a narrower command column.

## se-hud

| Element | Spec |
|---|---|
| `.se-hud__place` | Location name, bold, 1 line, ellipsis |
| `.se-hud__clock` | `HH:MM TZ` + `YYYY-MM-DD` small; `font-variant-numeric: tabular-nums`; computed with `Intl.DateTimeFormat(lang, {timeZone: scene.tz, timeZoneName:'short'})` |
| `.se-hud__heat` | `role="meter"`, `aria-valuemin=0`, `aria-valuemax=heatMax`, `aria-valuenow`, label "追跡度 / HEAT"; segments coloured `--se-heat-n` |
| `.se-hud__btn` | Notebook (N), Menu, JA/EN (L). 44px tap targets |

Heat critical (≥ max−1): add `.is-critical` to `.se-app` → inset red vignette on scene, 1.6s pulse (none under reduced motion), text "危険 / CRITICAL".

## se-commands

- Two states: `data-step="verbs"` and `data-step="targets"`.
- Verb button: number badge (1–9) + label. Desktop vertical list; mobile 3×3 grid.
- Target list replaces verbs; first entry is "← 戻る / Back" (Esc). Item targets show a 32px thumbnail.
- `aria-live` off; focus moves to the first target when entering targets, back to the chosen verb when returning.
- Disabled state only while text is typing (prevents double input); never for hidden content.

## se-msg

- Speaker plate (`.se-msg__who`) above text when a speaker exists; colour per character optional (`--se-who-color`).
- Typewriter at `--se-type-cps-normal`; instant with reduced motion or "Text speed: Instant".
- "▼" advance indicator when more lines wait. `aria-live="polite"` on the finished line only.
- Log button opens full history (S04 Log tab).

## se-toast

Stacked top-right (desktop) / under HUD (mobile), 2.6s, max 3. Types: `fact` (green), `item` (accent), `heat` (danger, includes reason), `time` (dim, "+30分 / +30 min").

## se-notebook (drawer)

- Desktop: right drawer 420px over the command column. Mobile: full-screen sheet.
- Tabs: 事実 Facts · 推理 My theories · 持ち物 Items · 人物 People · 時系列 Timeline · 地図 Map · ログ Log.
- Fact card: solid left border `--se-fact`, chapter tag, source ("Ayer Hotel conversation").
- Theory card: dashed border `--se-theory`, editable, can pin facts by id. Stored per save slot and survives capture retry.
- New entries get a dot badge on the tab and on the HUD Notebook button until viewed.

## se-terminal

- Full-screen, `--se-terminal-bg` / `--se-terminal-fg`, sans stack with `tabular-nums`, letter-spacing 0.04em (sans-only rule: no monospace face).
- Top status line from flags: `NET`, `VPN`, `TOR`, `AIRGAP`, `BATTERY` (whatever the scenario sets; renders `key: value` pairs from `choice.status`).
- Options rendered as `> command text` buttons, numbered. Chosen option types out, then result lines.
- Close only when `choice.cancel` is true.

## se-choice

Centred dialog, question + up to 6 options, numbered. Mobile: bottom sheet.

## se-capture

Full-screen dark red overlay: big "確保 / CAPTURED", place + local time, "by" agency, list "何が足取りを残したか / What gave you away" (last 3 heat reasons), buttons "チェックポイントから再開 / Retry from checkpoint" (default focus) and "タイトルへ / Title".

## se-ending

Result title, epilogue text, "史実では / In real life" note (from data), stats: play time, heat peak, captures, facts found / total.

## UI string keys (for `src/i18n/ui.json`)

| key | ja | en |
|---|---|---|
| ui.newGame | はじめから | New game |
| ui.continue | つづきから | Continue |
| ui.back | 戻る | Back |
| ui.notebook | 手帳 | Notebook |
| ui.heat | 追跡度 | HEAT |
| ui.critical | 危険 | CRITICAL |
| ui.retry | チェックポイントから再開 | Retry from checkpoint |
| ui.captured | 確保 | CAPTURED |
| ui.gaveAway | 何が足取りを残したか | What gave you away |
| ui.recap | これまでのあらすじ | The story so far |
| ui.resume | 再開する | Resume |
| tab.facts / theories / items / people / timeline / map / log | 事実 / 推理 / 持ち物 / 人物 / 時系列 / 地図 / ログ | Facts / Theories / Items / People / Timeline / Map / Log |
| verb.move / look / talk / ask / show / take / use / contact / think | 移動 / 見る / 話す / 聞く / 見せる / 取る / 使う / 連絡 / 考える | Move / Look / Talk / Ask / Show / Take / Use / Contact / Think |

## Keyboard map

| Key | Action |
|---|---|
| 1–9 | Pick verb / target / choice option |
| Esc / Backspace | Back / close panel |
| Space / Enter | Advance text |
| N | Notebook · M Map · L Language · S Save menu |
| Tab | Normal focus order (HUD → scene → message → commands) |

## Acceptance checks

1. All interactive elements ≥ 44×44 px on touch.
2. Every function works with keyboard only.
3. Heat state readable without colour (text + segment count).
4. Body text contrast ≥ 4.5:1 in dark and light.
5. No serif or monospace fonts anywhere.

## v0.3 Modern visual treatment (producer direction 2026-12-15: keep the 80s atmosphere, use 2026 visual tech)

The three-part Portopia layout stays as **structure**, not as boxes: the scene becomes a full-bleed cinematic backdrop and the message window, command list and HUD float over it as frosted glass panels (`.se-glass`).

| Layer (bottom → top) | Spec | Reduced motion |
|---|---|---|
| `.se-scene__fill` | Phones only: blurred, darkened copy of the background filling the screen | same |
| `.se-scene__art` | Background art. Desktop: full-bleed cover with slow Ken Burns drift (40s) and pointer parallax (±18/12px). Phones: whole 16:9 picture under the HUD, fading into the fill, gyro parallax | static |
| `.se-scene__overlay` | Art Director's surveillance overlay, fades in at heat ≥ max−1 | same |
| `.se-fx--grade` | Colour grade: edge vignette + red heat vignette `rgba(224,57,62, --heat×.55)` + bottom gradient for text legibility. Scene desaturates and gains contrast as `--heat` rises | no pulse |
| `canvas#rain` | Scene weather (rain in Hong Kong). Data hint: `scene.weather` = `rain` / `none` (ask to Tech Lead) | off |
| `.se-fx--grain` | Film grain (SVG turbulence, 7%, overlay blend) | static |
| Panels | `.se-glass`: backdrop blur 18px, 1px hairline, 18px radius, deep shadow | same |

Motion:
- New message lines fade in with a short rise and un-blur (380ms) on top of the typewriter.
- Verb → target switch uses the View Transitions API (`document.startViewTransition`) where supported, plain swap otherwise.
- Opening the notebook or the terminal applies depth-of-field to the scene (`.is-dimmed`: blur 10px, brightness .45), so the panel reads as foreground.
- Heat segments glow in their own colour when lit.

Terminal status line (agreed with Game Designer): `DEV / NET / TOR / KEY / ROOM`, from the five OPSEC slots. The hidden TRACE counter never appears in any UI element.

Think submenu (Game Designer): deduce, wait (30m / 60m / until morning), hint. "Wait" is listed first because waiting is how heat cools while hiding.

Performance budget: the FX layers must hold 60fps on a mid-range phone; rain density scales with screen area; all FX are skipped under `prefers-reduced-motion`.

## v0.3.1 Scene rendering moved to Art Director's SceneFX (2026-12-15)

Scene layers, parallax, weather, glow, grain and the CCTV heat overlay are rendered by `assets/art/fx/scene-fx.js` (`new SceneFX(el)`, `load(sceneDef)`, `setHeat(0..3)`) from layered art in `assets/art/scenes/<id>/`. The UI does **not** draw its own parallax, rain, grain or heat overlay; the v0.3 layer table above is superseded for those rows.

UI keeps: glass panels, legibility gradient behind panels, depth-of-field on `.se-scene` while notebook/terminal is open, line fade-in, View Transitions, heat meter.

Heat mapping (UI 0..max → SceneFX 0..3): 0 → 0, 1..<50% → 1, ≥50% → 2, ≥ max−1 → 3.

Phones: scene under the HUD at `min(50dvh, 64vw)` height with a mask fade. Open asks to Art Director: per-scene `focus` point for taller portrait crops; CCTV REC timestamp should take the game clock, not wall time.
